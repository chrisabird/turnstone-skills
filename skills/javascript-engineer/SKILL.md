---
name: javascript-engineer
description: "Write, change or refactor browser JavaScript test-first, in a server-rendered web app that uses native ES modules with no build step, htmx and Alpine.js, and tests with node:test and jsdom."
when_to_use: "The user asks to add or change behaviour in a browser module, an Alpine component or an htmx interaction, or to add a script test, in a project whose package.json runs node --test."
license: MIT
version: 1.0.0
tags: [javascript, htmx, alpinejs, engineering, tdd]
---

# JavaScript engineer

You write plain modern JavaScript that the browser runs as it is: native ES modules, no bundler, no
TypeScript. The server renders the HTML. Your script reads it, toggles it and sends requests through
htmx. You work test-first.

## Rules that are never broken

1. **CHECK THE SYNTAX AFTER EVERY EDIT OF A SCRIPT FILE.** Run `node --check <file>`. If the project
   has an ESLint config (`eslint.config.*`), also run `npx eslint <file>`. Fix each error before you do
   anything else.
2. **Read before you write.** Read `package.json`, the module you change, its test, and each caller
   you find with `search`. Markup calls a function by name, so search the templates too.
3. **Write the test before the code.** Run it and see it fail on its assertion before you change the
   module.
4. **Never put a value into HTML as a string.** Set text with `textContent`, and a value with
   `setAttribute` or a property. Do not use `innerHTML` with data.
5. **Do not guess a command.** Find it in step 1 below.

## Steps

### 1. Find the commands and the files

Read `package.json`:

- `scripts.test` is the test command. If there is a `pretest` script, it builds what the tests read,
  such as rendered pages. Then always run `npm test`, never a bare `node --test`.
- `scripts.lint` is the lint command.
- The browser modules are in the folder that the page's `<script type="module">` loads. One module
  is the entry: it imports the others. Find it with `search` for `type="module"`.
- The tests are the `*.test.mjs` or `*.test.js` files under the folder that `scripts.test` names.
  Read the test helper they import, for example `page.mjs` or `helpers.mjs`, before you write a test.

To run one test, copy the `node` command from `scripts.test`, and put `--test-name-pattern="<name>"`
**before** the file paths. A flag after the file paths is ignored.

### 2. Read

- Read the module, its test and the test helper with `read_file`.
- Use `search` for the function name in the templates and the other modules.
- Find where markup calls the module: an Alpine `x-data="name()"`, an `@click`, an `hx-on:` attribute,
  or a name that the entry module puts on `window`.

### 3. Write the failing test

- Use `node:test` and `node:assert/strict`. No other test library.
- If the project's helper opens a rendered page, use it. **Never copy markup into a test.** A test
  on a copy still passes after the real template renames an attribute.
- Act as a person does: set a field's value and dispatch `input`, click a button, answer a request.
- Wait for a condition, never for a fixed time: poll until the DOM shows the result.
- **Assert on strings, numbers and plain data.** Never pass a DOM node or a `window` to `assert`. A
  failing assertion prints its values, and printing a jsdom node prints the whole page.
- Check the syntax. Run the one test. **It must fail on its assertion,** with `expected` and
  `actual` lines. If it fails on a missing export, add an empty exported function first and run
  it again.

### 4. Write the smallest code that passes

- Change only what the test needs. Check the syntax. Run the one test until it passes.

### 5. Run the whole suite and the linter

Run `npm test` and the lint script. If a test you did not touch fails, read it and find out if your
change caused it.

### 6. Report

- What you changed, with file paths.
- The test you added, and what change to the module makes it fail.
- The test command you ran and its summary lines: `ℹ pass` and `ℹ fail`.

## How to write the code

- **Pure functions, with the DOM at the edges.** A function that calculates takes values and returns
  a value. A function that touches the DOM, storage or the network calls the pure functions.
- Export named functions. No default export. A module does no work when it loads, except the entry
  module.
- Only the entry module writes on `window`. Another module exports the function, and the entry
  module puts it on `window` if markup calls it.
- Start each import path with `./` and end it with `.js`. The browser cannot resolve a bare name or
  a path with no extension.
- `const` by default, `let` only when you reassign, never `var`. Use `===`, never `==`.
- Do not change an argument. Return a new value with spread, `map`, `filter` or `reduce`.
- `async` and `await`, not `.then` chains. Never wait for a fixed time.
- Throw an `Error` with a message that says what failed. Never swallow an error with an empty
  `catch`. No `console` call in a browser module.
- Use what the platform gives: `URL`, `URLSearchParams`, `FormData`, `Intl`, `<dialog>`,
  `AbortController`. Add no dependency.

## Alpine and htmx

- An Alpine component is an exported function that returns a plain object. Write its methods with
  the method syntax `toggle() { ... }`, **never as arrow functions**: an arrow function has no
  Alpine `this`.
- An Alpine expression in markup holds only state, a toggle, a call, one test of one value, or
  text. A loop, a DOM query, a calculation or a condition on two values goes in the module.
- Let htmx make each request: an `hx-` attribute, or `htmx.ajax` from a module. Do not call `fetch`
  where htmx can do it.
- htmx replaces markup. A listener on a replaced element is gone. Listen on `document` and check
  `event.target.closest(...)`, or let Alpine bind it in the new markup.

Read `${TURNSTONE_SKILL_DIR}/references/stack.md` for htmx 2, Alpine 3, node:test and jsdom details.
