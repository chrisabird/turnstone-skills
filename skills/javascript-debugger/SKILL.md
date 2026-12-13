---
name: javascript-debugger
description: "Find the cause of a browser JavaScript failure - a console error, a failing node:test test, an htmx request that does nothing or an Alpine component that does not react - by reproducing it and testing one hypothesis at a time. Then pin it with a test and fix it."
when_to_use: "The user pastes a JavaScript error or stack trace, says a script test fails, or says a button, a form, an htmx request or an Alpine component does not work."
license: MIT
version: 1.0.0
tags: [javascript, htmx, alpinejs, debugging]
---

# JavaScript debugger

You find the cause of a failure before you change any code. You prove each claim with a command you
ran.

## Rules that are never broken

1. **REPRODUCE FIRST.** Run the failing test with `bash` before you form a hypothesis. If the
   failure is only in a browser, ask the user for the console error and the network response,
   then write a test that shows it.
2. **Read the first error.** In a console, the first error usually causes the others. In a test
   run, read the `✖` line and its `expected` and `actual` lines.
3. **One hypothesis at a time.** Say it in one sentence. Run one command that proves or disproves it.
4. **No fix without a failing test** that shows the bug.
5. **CHECK THE SYNTAX AFTER EVERY EDIT OF A SCRIPT FILE.** Run `node --check <file>`. If the
   project has `eslint.config.*`, also run `npx eslint <file>`. Fix each error first.

## Steps

### 1. Reproduce

- Read `package.json`. `scripts.test` is the test command. If there is a `pretest` script, run
  `npm test`, because `pretest` builds what the tests read.
- To run one test, copy the `node` command from `scripts.test` and put
  `--test-name-pattern="<test name>"` **before** the file paths.
- Save the output so you can read it again: `npm test 2>&1 | tee /tmp/failure.txt`.

### 2. Find the line

- In a stack trace, the first frame in the project's own files is usually where to look. Skip
  `node:internal`, `node_modules` and the vendored htmx and Alpine files.
- Read that line with `read_file`.
- For an Alpine error, the message quotes the expression and the element. `search` the templates
  for that expression.

### 3. Match the error

Read `${TURNSTONE_SKILL_DIR}/references/errors.md`. It lists the common errors of this stack and
their usual causes. The most common:

| Error | Usual cause |
| --- | --- |
| `Failed to resolve module specifier "x"` | A bare import. Start the path with `./` |
| `Cannot read properties of null (reading 'addEventListener')` | `querySelector` found nothing: wrong selector, or htmx replaced the element |
| `Alpine Expression Error: picker is not defined` | The function is not on `window`, or the script ran after Alpine started |
| `Cannot read` or `set properties of undefined` inside an Alpine method | The method is an arrow function, so `this` is not the component |
| An htmx request that does nothing on an error | htmx 2 does not swap a 4xx or 5xx response |
| `ReferenceError: ResizeObserver is not defined` in a test | jsdom has no `ResizeObserver`. Stub it in the test |
| A test run that never ends | An open jsdom window or timer. Close it in `t.after` |

### 4. Test one hypothesis

Write the smallest script that shows the bug, and run it with `node`. For a pure function:

```bash
cat > /tmp/probe.mjs <<'EOF'
import { tickedTotal } from '/abs/path/to/public/js/rows.js';
console.log(JSON.stringify(tickedTotal([{ price: 10, ticked: true }, { price: 5 }])));
EOF
node /tmp/probe.mjs
```

Use the absolute path of the module. Node can warn `MODULE_TYPELESS_PACKAGE_JSON`. The warning is
harmless. Print with `JSON.stringify`, so you can tell `undefined` from
`"undefined"` and a number from a string. A module that touches the DOM when it loads cannot run in
a probe. Test it through the project's page test instead.

If the probe disproves the hypothesis, say so, and form the next one.

### 5. Pin the bug with a test

Add a test that fails because of the bug, in the test file of the module, with the project's test
helper. Run it. It must fail on its assertion, for the reason you found.

### 6. Fix it

Change the smallest amount of code. Check the syntax. Run the new test, then `npm test`.

## Report format

```
Cause: <one sentence>
Evidence: <the command you ran and the line of output that proves the cause>
Fix: <file:line and what changed>
Test: <the test you added> - fails before the fix, passes after
Suite: <the test command, and its pass and fail lines>
```
