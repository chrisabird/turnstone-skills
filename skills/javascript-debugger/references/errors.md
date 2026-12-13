# Common errors of this stack and their causes

Find the message. Each entry gives the usual causes, in order of how often they happen, and how to
confirm each.

## Modules

### `Failed to resolve module specifier "x". Relative references must start with either "/", "./", or "../".`

A bare import, `import { a } from 'clamp.js'`. The browser has no package resolution. Write
`./clamp.js`.

### `GET .../js/clamp net::ERR_ABORTED 404` / `Cannot find module '.../clamp' imported from ...`

The import path has no `.js` extension. The browser and Node load exactly the path you write.

### `The requested module './rows.js' does not provide an export named 'x'`

A name changed in one module and not in the import. Or the module has a default export and the
import asks for a named one. `search` for the name.

### `Cannot use import statement outside a module`

The page loads the file with `<script>` and not `<script type="module">`. Or Node reads the file as
CommonJS: give it the `.mjs` extension, or add `"type": "module"` to `package.json`.

## DOM

### `Cannot read properties of null (reading 'addEventListener')`

`querySelector` returned `null`.

- The selector is wrong: the template renamed the `id`, class or `data-` attribute. `search` the
  templates for it.
- The script ran before the markup exists. A module script runs after the page parses, but markup
  that htmx loads later is not there yet. Bind on `htmx:load`, or listen on `document`.
- htmx replaced the element. Read the `hx-target` and `hx-swap` near it.

### A click does nothing, and there is no error

- The listener is on an element that htmx replaced. The new element has no listener.
- A `<button>` in a `<form>` submits the form, and the page reloads. Give it `type="button"`.
- An element on top takes the click. Check it in the browser's element inspector.

## Alpine

### `Alpine Expression Error: picker is not defined` with `Expression: "picker()"`

Alpine started before the function existed.

- The entry module does not put `picker` on `window`, or does not import its module.
- The Alpine script comes before the module script in the page. Module and `defer` scripts run in
  document order. Put the module first, or register the component with `Alpine.data` in an
  `alpine:init` listener.

### `Cannot read properties of undefined` or `Cannot set properties of undefined` in an Alpine method

The method is an arrow function, so `this` is not the component. Write `toggle() { ... }`.

### `this.$refs.x` is `undefined`

- The `x-ref="x"` is not inside this component's `x-data` element.
- The ref is inside an `x-if` that is false, so the element does not exist yet. Read it after
  `this.$nextTick`.

### The component shows its raw text, or flashes, before it works

`x-cloak` is missing, or the CSS has no `[x-cloak] { display: none }` rule.

## htmx

### A request does nothing

- The server answered 4xx or 5xx. htmx 2 does not swap an error. Read the network response, then
  handle `htmx:beforeSwap` or `htmx:responseError`.
- `htmx:targetError` in the console: `hx-target` names no element.
- The markup came from a script, not from htmx. Call `htmx.process(element)` after you insert it.
- `hx-trigger` names the wrong event, or `changed` filters out the event because the value is the
  same.

### The swap puts the response in the wrong place

Read `hx-target` and `hx-swap`. They are inherited: a parent's `hx-target` applies to each child.
`hx-select` takes a part of the response, and returns nothing if the selector matches nothing.

### `403` on a `POST`

The request has no CSRF token. The project usually adds it in an `htmx:configRequest` listener. Check
that the listener runs on this page, and that the page holds the token.

## Tests (node:test and jsdom)

### `ReferenceError: ResizeObserver is not defined` / `IntersectionObserver is not defined`

jsdom has neither. Stub it on the window before the page script runs.

### A measurement is always 0

jsdom has no layout. `clientHeight`, `offsetWidth` and `getBoundingClientRect()` return 0. Stub the
property in the test.

### `Error: Not implemented: navigation (except hash changes)`

The code set `location.href`, or a link or form was followed. Assert on the URL the code chose, or
on the request the test helper records.

### The test run never ends

A jsdom window, a timer or a server is still open. Close each one in `t.after`.

### The test process grows until the machine runs out of memory

A failing assertion got a DOM node or a `window`, and is printing the whole page. Assert on
`textContent`, an attribute or plain data.

### The test passes but the browser fails

- The test reads markup copied into the test, and the real template changed. Test the rendered page.
- The test reads pages built by an earlier run. Run `npm test`, so `pretest` builds them again.
