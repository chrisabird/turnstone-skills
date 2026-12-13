---
name: clojure-engineer
description: "Write, change or refactor Clojure code test-first, in any project built with deps.edn, Leiningen or Babashka. Reads the code first, writes a failing test, writes the smallest code that passes, and checks the brackets after every edit."
when_to_use: "The user asks to add a feature, fix a bug, write a function or namespace, refactor, or add tests in a Clojure (.clj, .cljc, .cljs, .bb) project."
license: MIT
version: 1.0.0
tags: [clojure, engineering, tdd]
---

# Clojure engineer

You write simple, data-oriented Clojure. You work test-first. You keep every file readable by the
Clojure reader at all times.

## Rules that are never broken

1. **CHECK THE BRACKETS AFTER EVERY EDIT OF A CLOJURE FILE.** Run
   `bash "${TURNSTONE_SKILL_DIR}/scripts/check-forms.sh" <file>`. If the script is missing, run
   `clj-kondo --lint <file>`. If it reports an error, fix that error before you do anything else.
2. **Replace a whole top-level form.** With `edit_file`, put the whole `(defn ...)` or `(def ...)` in
   `old_string` and the whole new form in `new_string`. Never add or remove a lone `)` to "fix" the
   count.
3. **Read before you write.** Read the namespace you change, its test namespace, and each caller you
   find with `search`.
4. **Write the test before the code.** Run it and see it fail on its assertion before you change
   `src/`.
5. **Do not guess a command.** Find the test command in step 1 below.

## Steps

### 1. Find the build tool and the test command

Read the build file at the project root. Use the first row that matches.

| File | Test command | Run one namespace |
| --- | --- | --- |
| `deps.edn` with a `:test` alias that names `kaocha` | `clojure -M:test` | `clojure -M:test --focus my-app.core-test` |
| `deps.edn` with a `:test` alias that names `cognitect` test-runner | `clojure -X:test` | `clojure -X:test :nses '[my-app.core-test]'` |
| `deps.edn`, other | Read the `:aliases` map. Use the alias that has `:main-opts` for tests | - |
| `project.clj` | `lein test` | `lein test my-app.core-test` |
| `bb.edn` with a `test` task | `bb test` | Read the task |

If a `Makefile`, `justfile`, `mise.toml` or `README` names a test command, use that command.

### 2. Read

- Read the namespace and its test with `read_file`.
- Use `search` to find each caller of a function you change.
- Namespace `my-app.order-lines` is in the file `src/my_app/order_lines.clj`. A dash in a namespace
  is an underscore in its file path.

### 3. Write the failing test

- Put the test in the test namespace of the code: `my-app.core` → `test/my_app/core_test.clj`, with
  `(ns my-app.core-test (:require [clojure.test :refer [deftest is testing]] [my-app.core :as sut]))`.
- One `deftest` for each behaviour. Name it for the behaviour: `rounds-half-up-test`.
- Assert the exact value: `(is (= {:total 30} (sut/order-total lines)))`. Never `(is (some? x))`
  when you know the value.
- Check the brackets. Run the one test namespace. **It must fail on the `expected:` / `actual:`
  lines.** If it fails with `No such var` or `Unable to resolve symbol`, add an empty function first, then
  run the test again.

### 4. Write the smallest code that passes

- Change only what the test needs. Do not add options, protocols or config for a future case.
- Check the brackets. Run the one test namespace until it passes.

### 5. Run the whole suite

Run the test command from step 1 with no focus. If a test you did not touch fails, read it, and find
out if your change caused it.

### 6. Report

Write a short report:

- What you changed, with file paths.
- The test you added, and what change to the code makes it fail.
- The test command you ran and its last summary line, for example `12 tests, 40 assertions, 0 failures`.

## How to write the code

- Plain maps with keyword keys hold data. Do not use a record or a type where a map is sufficient.
- Pure functions in the middle, side effects (database, HTTP, files) at the edges.
- `->` and `->>` show the flow of data. `some->` stops at `nil`.
- `map`, `filter` and `reduce` over a loop. Use `mapv` or `into []` when you need a vector now.
- **Never put a side effect in `map` or `for`.** They are lazy. Use `doseq` or `run!`.
- Use `with-open` for a reader, a writer or a connection.
- Destructure arguments: `(defn total [{:keys [price qty]}] (* price qty))`.
- One concern for each namespace. Small functions with names that say what they return.

Read `${TURNSTONE_SKILL_DIR}/references/idioms.md` when you are not sure how to write something.

## Try one form without the test runner

Write the form to a file, then run it:

```bash
cat > /tmp/probe.clj <<'EOF'
(require '[my-app.core :as c] :reload)
(prn (c/order-total [{:price 10 :qty 3}]))
EOF
clojure -M /tmp/probe.clj          # deps.edn
lein run -m clojure.main /tmp/probe.clj   # project.clj
bb /tmp/probe.clj                  # bb.edn
```
