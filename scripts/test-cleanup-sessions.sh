#!/bin/sh
set -eu

SCRIPT_DIR=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
CLEANUP="$SCRIPT_DIR/cleanup-sessions"
TEST_DIR=$(mktemp -d)
trap 'rm -rf "$TEST_DIR"' EXIT HUP INT TERM
export OPENCODE_DB="$TEST_DIR/main.db"
export OPENCODE_LOCAL_DB="$TEST_DIR/local.db"

fail() {
  printf 'FAIL: %s\n' "$*" >&2
  exit 1
}

assert_sql() {
  actual=$(sqlite3 "$1" "$2")
  [ "$actual" = "$3" ] || fail "$2: expected '$3', got '$actual'"
}

seed_databases() {
  for db in "$OPENCODE_DB" "$OPENCODE_LOCAL_DB"; do
    sqlite3 "$db" <<'SQL'
PRAGMA foreign_keys=ON;
CREATE TABLE session (id TEXT PRIMARY KEY, parent_id TEXT, time_updated INTEGER, title TEXT, directory TEXT, revert TEXT);
CREATE TABLE message (id TEXT PRIMARY KEY, session_id TEXT REFERENCES session(id) ON DELETE CASCADE, time_created INTEGER, time_updated INTEGER, data TEXT);
CREATE TABLE part (id TEXT PRIMARY KEY, message_id TEXT REFERENCES message(id) ON DELETE CASCADE, session_id TEXT, data TEXT);
CREATE TABLE event_sequence (aggregate_id TEXT PRIMARY KEY, seq INTEGER);
CREATE TABLE event (id TEXT PRIMARY KEY, aggregate_id TEXT REFERENCES event_sequence(aggregate_id) ON DELETE CASCADE, type TEXT, data TEXT);
CREATE TEMP TABLE clock AS SELECT unixepoch() * 1000 AS now;
INSERT INTO session VALUES
  ('ses_active', NULL, (SELECT now FROM clock), 'Active', '/test', '{"messageID":"msg_old"}'),
  ('ses_old', NULL, (SELECT now - 90*86400000 FROM clock), 'Old', '/test', NULL),
  ('ses_keep', NULL, (SELECT now - 90*86400000 FROM clock), 'Protected', '/test', NULL),
  ('ses_child', 'ses_old', (SELECT now FROM clock), 'Recent child', '/test', NULL);
INSERT INTO message VALUES
  ('msg_old', 'ses_active', (SELECT now - 8*86400000 FROM clock), (SELECT now FROM clock), '{}'),
  ('msg_recent', 'ses_active', (SELECT now - 6*86400000 FROM clock), (SELECT now FROM clock), '{"parentID":"msg_old"}'),
  ('msg_ancient', 'ses_old', (SELECT now - 90*86400000 FROM clock), (SELECT now - 90*86400000 FROM clock), '{}'),
  ('msg_keep', 'ses_keep', (SELECT now - 90*86400000 FROM clock), (SELECT now FROM clock), '{}'),
  ('msg_child', 'ses_child', (SELECT now - 8*86400000 FROM clock), (SELECT now FROM clock), '{}');
INSERT INTO part VALUES
  ('prt_old', 'msg_old', 'ses_active', '{"text":"old content"}'),
  ('prt_recent', 'msg_recent', 'ses_active', '{"text":"recent content"}'),
  ('prt_keep', 'msg_keep', 'ses_keep', '{"text":"protected content"}');
INSERT INTO event_sequence VALUES ('ses_active', 10), ('ses_old', 4), ('ses_keep', 5);
INSERT INTO event VALUES
  ('evt_old', 'ses_active', 'message.updated.1', '{"info":{"id":"msg_old"}}'),
  ('evt_part', 'ses_active', 'message.part.updated.1', '{"part":{"messageID":"msg_old"}}'),
  ('evt_removed', 'ses_active', 'message.part.removed.1', '{"messageID":"msg_old"}'),
  ('evt_recent', 'ses_active', 'message.updated.1', '{"info":{"id":"msg_recent","parentID":"msg_old"}}'),
  ('evt_session', 'ses_active', 'session.updated.1', '{"info":{"id":"ses_active"}}'),
  ('evt_keep', 'ses_keep', 'message.updated.1', '{"info":{"id":"msg_keep"}}');
SQL
  done
}

seed_databases

# Dry runs list affected sessions and leave both databases unchanged.
before_main=$(sqlite3 "$OPENCODE_DB" '.dump')
before_local=$(sqlite3 "$OPENCODE_LOCAL_DB" '.dump')
preview=$("$CLEANUP" --trim-days 7 --keep-session ses_keep --list)
case "$preview" in
  *'main database: 3 messages'*'ses_active'*'local database: 3 messages'*) ;;
  *) fail "unexpected preview: $preview" ;;
esac
[ "$(sqlite3 "$OPENCODE_DB" '.dump')" = "$before_main" ] || fail 'dry run changed main database'
[ "$(sqlite3 "$OPENCODE_LOCAL_DB" '.dump')" = "$before_local" ] || fail 'dry run changed local database'

# Multiple batches, both schemas, protected sessions, newer children, and
# old-but-recently-updated messages are exercised in the same run.
execution=$("$CLEANUP" --trim-days=7 --batch-size=1 --keep-session=ses_keep --execute)
case "$execution" in
  *'main database: deleted 0/3 messages (0%); 3 remaining'*'main database: deleted 1/3 messages (33%); 2 remaining'*'main database: deleted 3/3 messages (100%); 0 remaining'*'local database: deleted 3/3 messages (100%); 0 remaining'*'Compacting database:'*) ;;
  *) fail "missing message-trimming progress: $execution" ;;
esac
for db in "$OPENCODE_DB" "$OPENCODE_LOCAL_DB"; do
  assert_sql "$db" 'SELECT COUNT(*) FROM session;' 4
  assert_sql "$db" 'SELECT group_concat(id) FROM (SELECT id FROM message ORDER BY id);' 'msg_keep,msg_recent'
  assert_sql "$db" 'SELECT group_concat(id) FROM (SELECT id FROM part ORDER BY id);' 'prt_keep,prt_recent'
  assert_sql "$db" 'SELECT group_concat(id) FROM (SELECT id FROM event ORDER BY id);' 'evt_keep,evt_recent,evt_session'
  assert_sql "$db" "SELECT seq FROM event_sequence WHERE aggregate_id='ses_active';" 10
  assert_sql "$db" "SELECT revert IS NULL FROM session WHERE id='ses_active';" 1
  assert_sql "$db" 'PRAGMA foreign_key_check;' ''
  assert_sql "$db" 'PRAGMA quick_check;' ok
done

# Reruns are harmless; older schemas without sync events also work.
sqlite3 "$OPENCODE_LOCAL_DB" 'DROP TABLE event; DROP TABLE event_sequence;'
"$CLEANUP" --trim-days 7 --execute >/dev/null
assert_sql "$OPENCODE_DB" 'SELECT COUNT(*) FROM message;' 1
assert_sql "$OPENCODE_LOCAL_DB" 'SELECT COUNT(*) FROM message;' 1
"$CLEANUP" --trim-days 7 --execute >/dev/null

# Whole-session deletion keeps its newer-child guard and default behavior.
if "$CLEANUP" --days 30 --execute >"$TEST_DIR/output" 2>&1; then
  fail 'session deletion accepted an old parent with a newer child'
fi
for db in "$OPENCODE_DB" "$OPENCODE_LOCAL_DB"; do
  sqlite3 "$db" "UPDATE session SET parent_id=NULL WHERE id='ses_child';"
done
execution=$("$CLEANUP" --days=30 --batch-size 1 --keep-session ses_keep --execute)
case "$execution" in
  *'main database: deleted 0/1 sessions (0%); 1 remaining'*'main database: deleted 1/1 sessions (100%); 0 remaining'*'local database: deleted 1/1 sessions (100%); 0 remaining'*) ;;
  *) fail "missing session-deletion progress: $execution" ;;
esac
for db in "$OPENCODE_DB" "$OPENCODE_LOCAL_DB"; do
  assert_sql "$db" 'SELECT COUNT(*) FROM session;' 3
  assert_sql "$db" "SELECT COUNT(*) FROM session WHERE id='ses_keep';" 1
done

for value in '' 0 -1 abc 1.5; do
  if "$CLEANUP" --trim-days="$value" >"$TEST_DIR/output" 2>&1; then
    fail "accepted invalid --trim-days=$value"
  fi
done
if "$CLEANUP" --trim-days >"$TEST_DIR/output" 2>&1; then
  fail 'accepted --trim-days without a value'
fi
if "$CLEANUP" --days 30 --trim-days 7 >"$TEST_DIR/output" 2>&1; then
  fail 'accepted conflicting retention modes'
fi
if "$CLEANUP" --trim-days 7 --days 30 >"$TEST_DIR/output" 2>&1; then
  fail 'accepted conflicting retention modes in reverse order'
fi

# Fresh fixtures exercise exact inclusion in both modes and both databases.
export OPENCODE_DB="$TEST_DIR/target-main.db"
export OPENCODE_LOCAL_DB="$TEST_DIR/target-local.db"
seed_databases
for db in "$OPENCODE_DB" "$OPENCODE_LOCAL_DB"; do
  sqlite3 "$db" "INSERT INTO session VALUES
    ('ses_keepsibling', NULL, (unixepoch() - 90*86400)*1000, 'Similar ID', '/test', NULL),
    ('ses_extra', NULL, (unixepoch() - 90*86400)*1000, 'Extra target', '/test', NULL);"
done
before_main=$(sqlite3 "$OPENCODE_DB" '.dump')
before_local=$(sqlite3 "$OPENCODE_LOCAL_DB" '.dump')

# Both argument styles, repeated IDs, and keep precedence share one predicate.
preview=$("$CLEANUP" --trim-days 7 --session ses_old --list)
case "$preview" in
  *'main database: 1 messages'*ses_old*'local database: 1 messages'*) ;;
  *) fail "unexpected parent-only trim preview: $preview" ;;
esac
case "$preview" in
  *ses_child*) fail 'targeting a parent implicitly selected child messages' ;;
esac
preview=$("$CLEANUP" --trim-days 7 --session ses_active --session=ses_old \
  --session ses_active --keep-session ses_old --list)
case "$preview" in
  *'main database: 1 messages'*'ses_active'*'local database: 1 messages'*) ;;
  *) fail "unexpected targeted trim preview: $preview" ;;
esac
case "$preview" in
  *ses_old*|*ses_keep*|*ses_child*) fail 'targeted trim listed an excluded session' ;;
esac
[ "$(sqlite3 "$OPENCODE_DB" '.dump')" = "$before_main" ] || fail 'targeted dry run changed main database'
[ "$(sqlite3 "$OPENCODE_LOCAL_DB" '.dump')" = "$before_local" ] || fail 'targeted dry run changed local database'

"$CLEANUP" --trim-days 7 --session=ses_active --session ses_old \
  --keep-session ses_old --batch-size 1 --execute >/dev/null
for db in "$OPENCODE_DB" "$OPENCODE_LOCAL_DB"; do
  assert_sql "$db" 'SELECT COUNT(*) FROM session;' 6
  assert_sql "$db" 'SELECT group_concat(id) FROM (SELECT id FROM message ORDER BY id);' 'msg_ancient,msg_child,msg_keep,msg_recent'
  assert_sql "$db" 'SELECT group_concat(id) FROM (SELECT id FROM part ORDER BY id);' 'prt_keep,prt_recent'
  assert_sql "$db" 'SELECT group_concat(id) FROM (SELECT id FROM event ORDER BY id);' 'evt_keep,evt_recent,evt_session'
  assert_sql "$db" "SELECT seq FROM event_sequence WHERE aggregate_id='ses_active';" 10
  assert_sql "$db" "SELECT revert IS NULL FROM session WHERE id='ses_active';" 1
done

# Selection does not override age or protection, and nonexistent IDs match nothing.
for args in '--session ses_active' '--session ses_keep --keep-session ses_keep' '--keep-session ses_keep --session ses_keep' '--session ses_missing'; do
  # Intentional word splitting: these fixed test cases contain separate flags.
  preview=$("$CLEANUP" --days 30 $args --list)
  case "$preview" in
    *'main database: 0 sessions'*'local database: 0 sessions'*) ;;
    *) fail "unexpected empty targeted preview: $preview" ;;
  esac
done
before_main=$(sqlite3 "$OPENCODE_DB" '.dump')
before_local=$(sqlite3 "$OPENCODE_LOCAL_DB" '.dump')
"$CLEANUP" --trim-days 7 --session ses_missing --execute >/dev/null
[ "$(sqlite3 "$OPENCODE_DB" '.dump')" = "$before_main" ] || fail 'missing target changed main database'
[ "$(sqlite3 "$OPENCODE_LOCAL_DB" '.dump')" = "$before_local" ] || fail 'missing target changed local database'

# A selected parent still cannot be deleted when it has a newer child.
if "$CLEANUP" --days 30 --session ses_old --execute >"$TEST_DIR/output" 2>&1; then
  fail 'targeted deletion bypassed the newer-child guard'
fi
[ "$(sqlite3 "$OPENCODE_DB" '.dump')" = "$before_main" ] || fail 'blocked deletion changed main database'
[ "$(sqlite3 "$OPENCODE_LOCAL_DB" '.dump')" = "$before_local" ] || fail 'blocked deletion changed local database'

# Older children outside the selection, or explicitly protected, also block
# parent deletion. Selecting both eligible IDs permits the full intended set.
for db in "$OPENCODE_DB" "$OPENCODE_LOCAL_DB"; do
  sqlite3 "$db" "UPDATE session SET time_updated=(unixepoch() - 90*86400)*1000 WHERE id='ses_child';"
done
if "$CLEANUP" --days 30 --session ses_old --execute >"$TEST_DIR/output" 2>&1; then
  fail 'parent deletion accepted an excluded older child'
fi
if "$CLEANUP" --days 30 --session ses_old --session ses_child --keep-session ses_child --execute >"$TEST_DIR/output" 2>&1; then
  fail 'parent deletion accepted a protected older child'
fi
preview=$("$CLEANUP" --days 30 --session ses_old --session ses_child --list)
case "$preview" in
  *'main database: 2 sessions'*'local database: 2 sessions'*) ;;
  *) fail "unexpected parent-and-child preview: $preview" ;;
esac
for db in "$OPENCODE_DB" "$OPENCODE_LOCAL_DB"; do
  assert_sql "$db" 'SELECT COUNT(*) FROM session;' 6
  sqlite3 "$db" "UPDATE session SET time_updated=unixepoch()*1000 WHERE id='ses_child';"
done

# An unrelated old parent does not block deletion; matching is exact, not a prefix.
preview=$("$CLEANUP" --days 30 --session ses_keep --session=ses_extra --list)
case "$preview" in
  *'main database: 2 sessions'*ses_keep*ses_extra*'local database: 2 sessions'*) ;;
  *'main database: 2 sessions'*ses_extra*ses_keep*'local database: 2 sessions'*) ;;
  *) fail "unexpected targeted deletion preview: $preview" ;;
esac
case "$preview" in
  *ses_old*|*ses_keepsibling*) fail 'targeted deletion listed an excluded session' ;;
esac
"$CLEANUP" --days 30 --session ses_keep --session=ses_extra --batch-size 1 --execute >/dev/null
for db in "$OPENCODE_DB" "$OPENCODE_LOCAL_DB"; do
  assert_sql "$db" 'SELECT group_concat(id) FROM (SELECT id FROM session ORDER BY id);' 'ses_active,ses_child,ses_keepsibling,ses_old'
  assert_sql "$db" 'SELECT group_concat(id) FROM (SELECT id FROM message ORDER BY id);' 'msg_ancient,msg_child,msg_recent'
  assert_sql "$db" 'SELECT group_concat(id) FROM (SELECT id FROM part ORDER BY id);' 'prt_recent'
  assert_sql "$db" 'PRAGMA foreign_key_check;' ''
  assert_sql "$db" 'PRAGMA quick_check;' ok
done
assert_sql "$OPENCODE_DB" "SELECT COUNT(*) FROM event_sequence WHERE aggregate_id='ses_keep';" 0

# IDs are validated before SQL interpolation for both selection and protection.
for flag in --session --keep-session; do
  for value in '' ses_ invalid ses_valid/invalid 'ses_valid invalid' "ses_valid' OR 1=1 --"; do
    if "$CLEANUP" "$flag=$value" >"$TEST_DIR/output" 2>&1; then
      fail "accepted invalid $flag=$value"
    fi
  done
  if "$CLEANUP" "$flag" >"$TEST_DIR/output" 2>&1; then
    fail "accepted $flag without a value"
  fi
done

# Percentage retention uses original per-session counts, not shrinking batches.
for percentage in 5 10 100; do
  export OPENCODE_DB="$TEST_DIR/percent-$percentage-main.db"
  export OPENCODE_LOCAL_DB="$TEST_DIR/percent-$percentage-local.db"
  seed_databases
  for db in "$OPENCODE_DB" "$OPENCODE_LOCAL_DB"; do
    sqlite3 "$db" <<'SQL'
PRAGMA foreign_keys=ON;
DELETE FROM event;
DELETE FROM event_sequence;
DELETE FROM session;
CREATE TEMP TABLE sizes (id TEXT, size INTEGER);
INSERT INTO sizes VALUES ('ses_large',401), ('ses_medium',120), ('ses_small',7),
  ('ses_empty',0), ('ses_keep',400), ('ses_child',100), ('ses_ties',21), ('ses_exact',10);
INSERT INTO session
  SELECT id, CASE WHEN id='ses_child' THEN 'ses_large' END,
    unixepoch()*1000, id, '/percent', NULL FROM sizes;
WITH RECURSIVE numbers(n) AS (VALUES(1) UNION ALL SELECT n+1 FROM numbers WHERE n<401)
INSERT INTO message
  SELECT printf('msg_%s_%04d',id,n), id,
    CASE WHEN id='ses_ties' THEN 1000 ELSE n*1000 END, unixepoch()*1000, '{}'
  FROM sizes JOIN numbers ON n<=size;
INSERT INTO part SELECT 'prt_'||id, id, session_id, '{"text":"fixture"}' FROM message;
INSERT INTO event_sequence SELECT id, 1000 FROM session;
INSERT INTO event SELECT 'evt_'||id, session_id, 'message.updated.1',
  json_object('info', json_object('id',id)) FROM message;
UPDATE session SET revert=json_object('messageID', 'msg_'||id||'_0001')
  WHERE id<>'ses_empty';
SQL
  done
  case "$percentage" in
    5) expected_large=21; expected_medium=10; expected_ties=10 ;;
    10) expected_large=41; expected_medium=12; expected_ties=10 ;;
    100) expected_large=401; expected_medium=120; expected_ties=21 ;;
  esac
  # Repeated selections include a protected ID and leave the child unselected.
  set -- --keep-percent "$percentage" --session ses_large --session=ses_medium \
    --session ses_small --session ses_empty --session ses_exact --session ses_ties \
    --session ses_keep --keep-session ses_keep --batch-size 37
  before_main=$(sqlite3 "$OPENCODE_DB" '.dump')
  before_local=$(sqlite3 "$OPENCODE_LOCAL_DB" '.dump')
  preview=$("$CLEANUP" "$@" --list)
  case "$preview" in
    *"keep newest $expected_large of 401; $percentage%, minimum 10"*) ;;
    *) fail "incorrect percentage preview: $preview" ;;
  esac
  case "$preview" in
    *' / ses_keep:'*|*' / ses_child:'*|*'deleted '*|*'Compacting database:'*) fail 'percentage preview included excluded sessions or execution progress' ;;
  esac
  [ "$(sqlite3 "$OPENCODE_DB" '.dump')" = "$before_main" ] || fail 'percentage dry run changed main database'
  [ "$(sqlite3 "$OPENCODE_LOCAL_DB" '.dump')" = "$before_local" ] || fail 'percentage dry run changed local database'

  # An older local schema without sync events remains supported.
  if [ "$percentage" -eq 10 ]; then
    sqlite3 "$OPENCODE_LOCAL_DB" 'DROP TABLE event; DROP TABLE event_sequence;'
  fi
  execution=$("$CLEANUP" "$@" --execute)
  if [ "$percentage" -lt 100 ]; then
    to_delete=$((401 - expected_large))
    case "$execution" in
      *"main database / ses_large: deleted 0/$to_delete messages (0%); $to_delete remaining"*"main database / ses_large: deleted 37/$to_delete messages"*"main database / ses_large: deleted $to_delete/$to_delete messages (100%); 0 remaining"*"local database / ses_large: deleted $to_delete/$to_delete messages (100%); 0 remaining"*) ;;
      *) fail "missing percentage batch progress: $execution" ;;
    esac
  else
    case "$execution" in
      *'deleted '*) fail '100% retention unexpectedly deleted messages' ;;
    esac
  fi
  for db in "$OPENCODE_DB" "$OPENCODE_LOCAL_DB"; do
    assert_sql "$db" 'SELECT COUNT(*) FROM session;' 8
    assert_sql "$db" "SELECT COUNT(*) FROM message WHERE session_id='ses_large';" "$expected_large"
    assert_sql "$db" "SELECT MIN(time_created) FROM message WHERE session_id='ses_large';" "$(((402 - expected_large) * 1000))"
    assert_sql "$db" "SELECT COUNT(*) FROM message WHERE session_id='ses_medium';" "$expected_medium"
    assert_sql "$db" "SELECT COUNT(*) FROM message WHERE session_id='ses_small';" 7
    assert_sql "$db" "SELECT COUNT(*) FROM message WHERE session_id='ses_empty';" 0
    assert_sql "$db" "SELECT COUNT(*) FROM message WHERE session_id='ses_exact';" 10
    assert_sql "$db" "SELECT COUNT(*) FROM message WHERE session_id='ses_keep';" 400
    assert_sql "$db" "SELECT COUNT(*) FROM message WHERE session_id='ses_child';" 100
    assert_sql "$db" "SELECT COUNT(*) FROM message WHERE session_id='ses_ties';" "$expected_ties"
    assert_sql "$db" "SELECT MAX(id) FROM message WHERE session_id='ses_ties';" 'msg_ses_ties_0021'
    expected_total=$((expected_large + expected_medium + expected_ties + 7 + 10 + 400 + 100))
    assert_sql "$db" 'SELECT COUNT(*) FROM part;' "$expected_total"
    assert_sql "$db" 'PRAGMA foreign_key_check;' ''
    assert_sql "$db" 'PRAGMA quick_check;' ok
    if [ "$percentage" -lt 100 ]; then
      assert_sql "$db" "SELECT MIN(id) FROM message WHERE session_id='ses_ties';" 'msg_ses_ties_0012'
      assert_sql "$db" "SELECT revert IS NULL FROM session WHERE id='ses_large';" 1
    fi
  done
  assert_sql "$OPENCODE_DB" 'SELECT COUNT(*) FROM event;' "$expected_total"
  assert_sql "$OPENCODE_DB" "SELECT seq FROM event_sequence WHERE aggregate_id='ses_large';" 1000

  if [ "$percentage" -eq 5 ]; then
    # Without an inclusion filter, independently trim every unprotected session.
    "$CLEANUP" --keep-percent=5 --keep-session ses_keep --execute >/dev/null
    assert_sql "$OPENCODE_DB" "SELECT COUNT(*) FROM message WHERE session_id='ses_child';" 10
    assert_sql "$OPENCODE_DB" "SELECT COUNT(*) FROM message WHERE session_id='ses_large';" 10
    assert_sql "$OPENCODE_DB" "SELECT COUNT(*) FROM message WHERE session_id='ses_keep';" 400
    before_main=$(sqlite3 "$OPENCODE_DB" '.dump')
    preview=$("$CLEANUP" --keep-percent 5 --session ses_missing --list)
    case "$preview" in
      *'main database: no matching sessions'*'local database: no matching sessions'*) ;;
      *) fail "unexpected missing-session percentage preview: $preview" ;;
    esac
    [ "$(sqlite3 "$OPENCODE_DB" '.dump')" = "$before_main" ] || fail 'missing percentage target changed database'
  fi
done

# A database configured as both main and local must not be percentage-trimmed twice.
execution=$(OPENCODE_LOCAL_DB="$OPENCODE_DB" "$CLEANUP" --keep-percent 10 --session ses_large --batch-size 050 --execute)
assert_sql "$OPENCODE_DB" "SELECT COUNT(*) FROM message WHERE session_id='ses_large';" 41
case "$execution" in
  *'local database /'*) fail 'processed a shared database twice' ;;
esac

# A failed batch rolls back messages, parts, and sync events together while
# leaving previously committed batches intact. Connection-local snapshots must
# not leak into the application schema or prevent a later retry.
sqlite3 "$OPENCODE_DB" "CREATE TRIGGER fail_message_delete BEFORE DELETE ON message
  WHEN OLD.id='msg_ses_large_0366'
  BEGIN SELECT RAISE(ABORT, 'fixture deletion failure'); END;"
if OPENCODE_LOCAL_DB="$OPENCODE_DB" "$CLEANUP" --keep-percent 5 --session ses_large --batch-size 5 --execute >"$TEST_DIR/output" 2>&1; then
  fail 'ignored a failed message-deletion batch'
fi
assert_sql "$OPENCODE_DB" "SELECT COUNT(*) FROM message WHERE session_id='ses_large';" 36
assert_sql "$OPENCODE_DB" "SELECT MIN(id) FROM message WHERE session_id='ses_large';" 'msg_ses_large_0366'
assert_sql "$OPENCODE_DB" "SELECT COUNT(*) FROM part WHERE session_id='ses_large';" 36
assert_sql "$OPENCODE_DB" "SELECT COUNT(*) FROM event WHERE aggregate_id='ses_large';" 36
assert_sql "$OPENCODE_DB" "SELECT COUNT(*) FROM sqlite_master WHERE name LIKE 'cleanup_%';" 0
assert_sql "$OPENCODE_DB" 'PRAGMA foreign_key_check;' ''
sqlite3 "$OPENCODE_DB" 'DROP TRIGGER fail_message_delete;'
OPENCODE_LOCAL_DB="$OPENCODE_DB" "$CLEANUP" --keep-percent 5 --session ses_large --batch-size 5 --execute >/dev/null
assert_sql "$OPENCODE_DB" "SELECT COUNT(*) FROM message WHERE session_id='ses_large';" 10
assert_sql "$OPENCODE_DB" "SELECT COUNT(*) FROM event WHERE aggregate_id='ses_large';" 10

for value in '' 0 -1 abc 1.5; do
  if "$CLEANUP" --batch-size="$value" >"$TEST_DIR/output" 2>&1; then
    fail "accepted invalid --batch-size=$value"
  fi
done

for value in '' 0 101 -1 abc 1.5; do
  if "$CLEANUP" --keep-percent="$value" >"$TEST_DIR/output" 2>&1; then
    fail "accepted invalid --keep-percent=$value"
  fi
done
if "$CLEANUP" --keep-percent >"$TEST_DIR/output" 2>&1; then
  fail 'accepted --keep-percent without a value'
fi
for args in '--keep-percent 5 --days 30' '--days 30 --keep-percent 5' \
  '--keep-percent 5 --trim-days 7' '--trim-days 7 --keep-percent 5'; do
  if "$CLEANUP" $args >"$TEST_DIR/output" 2>&1; then
    fail "accepted conflicting modes: $args"
  fi
done

printf 'PASS: session deletion, age/percentage trimming, session targeting, and batch progress\n'
