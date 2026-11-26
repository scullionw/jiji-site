#!/usr/bin/env python3
"""Author the demo stacks in the scratch clone of jj: five workstreams by a
made-up author, each a small real edit, with staged ages."""
import datetime
import os
import pathlib
import subprocess
import sys

REPO = pathlib.Path(sys.argv[1])
CONFIG = sys.argv[2]
NOW = datetime.datetime.now().astimezone()


def jj(*args, ago=None):
    env = dict(os.environ, JJ_CONFIG=CONFIG)
    if ago is not None:
        stamp = (NOW - ago).isoformat(timespec="seconds")
        env["JJ_TIMESTAMP"] = stamp
        env["JJ_OP_TIMESTAMP"] = stamp
    done = subprocess.run(["jj", *args], cwd=REPO, env=env, capture_output=True, text=True)
    if done.returncode != 0:
        sys.exit(f"jj {' '.join(args)}\n{done.stderr}")
    return done.stdout


def edit(path, old, new):
    file = REPO / path
    text = file.read_text()
    if old not in text:
        sys.exit(f"{path}: anchor not found: {old[:60]!r}")
    file.write_text(text.replace(old, new, 1))


def append(path, text):
    file = REPO / path
    file.write_text(file.read_text() + text)


def change(base, message, ago, edits, bookmark=None):
    """One change on `base` (None: on the working copy's parent chain)."""
    if base is None:
        jj("new", "-m", message, ago=ago)
    else:
        jj("new", base, "-m", message, ago=ago)
    edits()
    jj("status", ago=ago)
    if bookmark:
        jj("bookmark", "create", bookmark, "-r", "@", ago=ago)


H = lambda n: datetime.timedelta(hours=n)
M = lambda n: datetime.timedelta(minutes=n)

# ── parallel-tag-fetch: two changes, well behind trunk ──
change(
    "roots(ancestors(trunk(), 35))",
    "git: fetch tags alongside bookmarks in one pass",
    H(52),
    lambda: edit(
        "lib/src/git.rs",
        "    pub fn fetch(",
        "    /// Tags named by the remote's refspecs are fetched in the same pass as\n"
        "    /// its bookmarks, so a fetch is one round trip however many tag\n"
        "    /// patterns the remote has.\n"
        "    pub fn fetch(",
    ),
)
change(
    None,
    "git: report skipped tag refspecs in fetch summary",
    H(30),
    lambda: append(
        "docs/git-compatibility.md",
        "\nA fetch reports the tag refspecs it skipped, with the reason for each, in\n"
        "the same summary that lists the bookmarks it updated.\n",
    ),
    bookmark="parallel-tag-fetch",
)

# ── docs-trunk-forks: one change on trunk ──
change(
    "trunk()",
    "docs: point trunk() at upstream in forks",
    H(27),
    lambda: edit(
        "docs/revsets.md",
        "  ```toml\n  [revset-aliases]\n  'trunk()' = 'your-bookmark@your-remote'\n  ```\n",
        "  ```toml\n  [revset-aliases]\n  'trunk()' = 'your-bookmark@your-remote'\n  ```\n\n"
        "  In a fork, point it at the repository you send changes to rather than\n"
        "  at your own copy, so `trunk()` follows the branch your work lands on:\n\n"
        "  ```toml\n  [revset-aliases]\n  'trunk()' = 'main@upstream'\n  ```\n",
    ),
    bookmark="docs-trunk-forks",
)

# ── templater-width: one change, nine behind ──
change(
    "roots(ancestors(trunk(), 10))",
    "templater: add width() for padded columns",
    H(7),
    lambda: edit(
        "docs/templates.md",
        "* `pad_start(width: Integer, content: Template, [fill_char: Template])`: Pad (or",
        "* `width(content: Template) -> Integer`: The number of terminal columns the\n"
        "  rendered `content` takes, for sizing a padded column to its widest entry.\n"
        "* `pad_start(width: Integer, content: Template, [fill_char: Template])`: Pad (or",
    ),
    bookmark="templater-width",
)

# ── index stats: two changes, three behind ──
change(
    "roots(ancestors(trunk(), 4))",
    "index: count commits per segment",
    H(26),
    lambda: edit(
        "cli/src/commands/debug/index.rs",
        "/// Show commit index stats\n",
        "/// Show commit index stats\n///\n"
        "/// Each segment of the index is listed with the number of commits it\n"
        "/// holds, newest segment first.\n",
    ),
)
change(
    None,
    "index: show segment stats in jj debug index",
    H(5),
    lambda: edit(
        "cli/src/commands/debug/index.rs",
        "pub struct DebugIndexArgs {}",
        "pub struct DebugIndexArgs {\n"
        "    /// Show each segment's commit count and size on disk\n"
        "    #[arg(long)]\n"
        "    segments: bool,\n"
        "}",
    ),
)

# ── op-log-filter: the stack the working copy sits on ──
ARG = '''    no_graph: bool,

    /// Show only operations whose description matches the given pattern
    ///
    /// The pattern is a [string pattern], e.g. `glob:"rebase*"`. Applied
    /// before `--limit`, so `-n 5 --description rebase` shows the five most
    /// recent rebases.
    ///
    /// [string pattern]:
    ///     https://docs.jj-vcs.dev/latest/revsets/#string-patterns
    #[arg(long, value_name = "PATTERN")]
    description: Option<String>,
'''
OLD_STREAM = '''    let stream =
        op_walk::walk_ancestors(slice::from_ref(current_op)).take(args.limit.unwrap_or(usize::MAX));
'''
NEW_STREAM = '''    let description_matcher = args
        .description
        .as_deref()
        .map(|text| StringPattern::parse(text).map(|pattern| pattern.to_matcher()))
        .transpose()?;
    let stream = op_walk::walk_ancestors(slice::from_ref(current_op))
        .try_filter(|op| {
            let keep = description_matcher
                .as_ref()
                .is_none_or(|matcher| matcher.is_match(&op.metadata().description));
            future::ready(keep)
        })
        .take(args.limit.unwrap_or(usize::MAX));
'''


def op_log_filter():
    path = "cli/src/commands/operation/log.rs"
    edit(path, "    no_graph: bool,\n", ARG)
    edit(path, OLD_STREAM, NEW_STREAM)


change("trunk()", "op log: filter operations by description", H(3), op_log_filter)
change(
    None,
    "docs: describe op log --description",
    H(2),
    lambda: append(
        "docs/operation-log.md",
        "\n## Finding an operation\n\n"
        "`jj op log --description <pattern>` lists only the operations whose\n"
        "description matches a [string pattern](revsets.md#string-patterns). The\n"
        "filter applies before `--limit`, so `jj op log -n 5 --description rebase`\n"
        "shows the five most recent rebases.\n",
    ),
)
change(
    None,
    "tests: cover op log --description",
    M(54),
    lambda: append(
        "cli/tests/test_operations.rs",
        "\n#[test]\nfn test_op_log_description_filter() {\n"
        "    let test_env = TestEnvironment::default();\n"
        "    test_env.run_jj_in(\".\", [\"git\", \"init\", \"repo\"]).success();\n"
        "    let work_dir = test_env.work_dir(\"repo\");\n"
        "    work_dir.run_jj([\"describe\", \"-m\", \"first\"]).success();\n"
        "    work_dir.run_jj([\"new\"]).success();\n\n"
        "    let output = work_dir.run_jj([\"op\", \"log\", \"--description\", \"glob:describe*\", \"-T\", \"description\"]);\n"
        "    insta::assert_snapshot!(output, @\"\");\n"
        "}\n",
    ),
    bookmark="op-log-filter",
)
jj("new", ago=M(1))
print(jj("log", "-r", "trunk()..", "-T", 'change_id.shortest(8) ++ " " ++ description.first_line() ++ " " ++ committer.timestamp().ago() ++ " " ++ bookmarks ++ "\n"'))
