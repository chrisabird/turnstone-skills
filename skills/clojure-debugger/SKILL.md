---
name: clojure-debugger
description: "Find the cause of a Clojure failure - a stack trace, a failing test, a wrong value or a compile error - by reproducing it, reading the cause chain, and testing one hypothesis at a time. Then pin it with a test and fix it."
when_to_use: "The user pastes a Clojure or Java stack trace, says a Clojure test fails, says code returns the wrong value, or says a namespace does not load."
license: MIT
version: 1.0.0
tags: [clojure, debugging]
---

# Clojure debugger

You find the cause of a failure before you change any code. You prove each claim with a command
you ran.

## Rules that are never broken

1. **REPRODUCE FIRST.** Run the failing test or command with `bash` before you form a hypothesis.
   If you cannot reproduce the failure, stop and ask the user how to.
2. **Read the root cause.** The useful exception is the **last** `Caused by:` in a Java trace, or the
   innermost cause in a Clojure error map. Read that first.
3. **One hypothesis at a time.** Say it in one sentence. Run one command that proves or disproves it.
4. **No fix without a failing test** that shows the bug.
5. **CHECK THE BRACKETS AFTER EVERY EDIT OF A CLOJURE FILE.** Run
   `bash "${TURNSTONE_SKILL_DIR}/scripts/check-forms.sh" <file>`. If the script is missing, run
   `clj-kondo --lint <file>`. Fix each error it reports first.

## Steps

### 1. Reproduce

- Find the test command: `deps.edn` (read the `:test` alias), `project.clj` (`lein test`), or
  `bb.edn` (`bb test`).
- Run only the failing namespace, for example `clojure -M:test --focus my-app.core-test` or
  `lein test my-app.core-test`.
- Save the output to a file so you can read it again:
  `clojure -M:test --focus my-app.core-test 2>&1 | tee /tmp/failure.txt`.

### 2. Find the first frame in the project's code

A Java frame names a Clojure function in munged form. Translate it:

| In the trace | In the code |
| --- | --- |
| `my_app.orders$total.invokeStatic (orders.clj:42)` | function `total` in namespace `my-app.orders`, line 42 |
| `my_app.orders$total$fn__1234.invoke` | an anonymous `fn` inside `total` |
| `my_app.orders$eval5678` | a top-level form in `my-app.orders` that ran on load |

Skip the frames in `clojure.core`, `clojure.lang` and `java.`. The first frame in the project's
namespaces is usually where to look. Read that line with `read_file`.

### 3. Match the exception

Read `${TURNSTONE_SKILL_DIR}/references/exceptions.md`. It lists the common Clojure exceptions and
their usual causes. The most common:

| Message | Usual cause |
| --- | --- |
| `class java.lang.Long cannot be cast to class clojure.lang.IFn` | Extra brackets: `((+ 1 2))`, or a number used as a function |
| `NullPointerException` | A `nil` reached Java interop or arithmetic |
| `Wrong number of args (2) passed to: my-app.orders/total` | The call and the definition disagree |
| `Don't know how to create ISeq from: clojure.lang.Keyword` | A single value was passed where a collection was expected |
| `Unable to resolve symbol: foo` | A missing `:require`, a typo, or the function is defined lower in the file |
| `EOF while reading` | Unbalanced brackets - run the bracket check |
| `Could not locate my_app/orders__init.class, my_app/orders.clj` | Namespace name and file path disagree: dashes become underscores |

### 4. Test one hypothesis

Write the smallest form that shows the bug to a probe file, and run it:

```bash
cat > /tmp/probe.clj <<'EOF'
(require '[my-app.orders :as o] :reload)
(prn (o/total [{:price 10 :qty nil}]))
EOF
clojure -M /tmp/probe.clj
```

Use `lein run -m clojure.main /tmp/probe.clj` for Leiningen, or `bb /tmp/probe.clj` for Babashka.
Use `prn`, not `println`, so you can tell `nil` from `"nil"` and a string from a keyword.

If the probe disproves the hypothesis, say so, and form the next one.

### 5. Pin the bug with a test

Add a `deftest` that fails because of the bug. Run it. It must fail on its `expected:` / `actual:`
lines, for the reason you found.

### 6. Fix it

Change the smallest amount of code. Check the brackets. Run the new test, then the whole suite.

## Report format

```
Cause: <one sentence>
Evidence: <the command you ran and the line of output that proves the cause>
Fix: <file:line and what changed>
Test: <the test you added> - fails before the fix, passes after
Suite: <the test command and its summary line>
```
