# The stack: htmx 2, Alpine 3, node:test and jsdom

## htmx 2

### Attributes

| Attribute | Does |
| --- | --- |
| `hx-get`, `hx-post`, `hx-put`, `hx-patch`, `hx-delete` | Send a request to the URL |
| `hx-target="#list"` | Put the response in this element. `closest tr`, `this` and `next .x` also work |
| `hx-swap="outerHTML"` | How to put it in: `innerHTML` (default), `outerHTML`, `beforeend`, `afterend`, `none` |
| `hx-trigger="input changed delay:300ms"` | The event that sends the request. `load`, `revealed` and `every 5s` also work |
| `hx-include="#filters"` | Send the fields of another element too |
| `hx-vals='{"page": 2}'` | Send extra values (JSON) |
| `hx-select="#rows"` | Take only this part of the response |
| `hx-swap-oob="true"` | On an element in the response: replace the element with the same `id` anywhere on the page |
| `hx-confirm="Delete this?"` | Ask before the request |
| `hx-indicator`, `hx-disabled-elt` | Show a spinner, disable a control, while the request runs |
| `hx-push-url="true"` | Put the URL in the address bar |
| `hx-on:htmx:after-request="..."` | Run code on an htmx event. Short form: `hx-on::after-request` |

### Events

| Event | Use it to |
| --- | --- |
| `htmx:configRequest` | Add a header or a value: `event.detail.headers['X-CSRF-Token'] = token` |
| `htmx:beforeSwap` | Swap an error response: set `event.detail.shouldSwap = true` |
| `htmx:afterSwap`, `htmx:afterSettle` | Act on the new markup |
| `htmx:load` | Runs for each new piece of content. Bind behaviour here, not on page load |
| `htmx:responseError` | Show that a request failed |

### Facts that cause bugs

- htmx 2 does **not** swap a 4xx or 5xx response by default. Handle it in `htmx:beforeSwap` or
  `htmx:responseError`.
- htmx 2 sends the values of a `DELETE` in the query string, not the body.
- The htmx 1 form `hx-on="click: ..."` does not work in htmx 2. Use `hx-on:click="..."`.
- Markup that a script inserts gets no htmx behaviour until you call `htmx.process(element)`.
- The server can steer htmx with response headers: `HX-Trigger`, `HX-Redirect`, `HX-Refresh`,
  `HX-Retarget`, `HX-Reswap`.
- `htmx.ajax('POST', url, { target, swap, values })` returns a promise.

## Alpine 3

### Directives

| Directive | Does |
| --- | --- |
| `x-data="picker()"` | Make a component from the object the function returns |
| `x-init`, `init()` | Run when the component starts. Alpine calls a method named `init` itself |
| `destroy()` | Alpine calls it when the element leaves the page. Disconnect observers here |
| `x-show`, `x-if` | Hide with CSS; add or remove. `x-if` and `x-for` go on a `<template>` |
| `x-for="row in rows" :key="row.id"` | Repeat. Always give a `:key` |
| `x-model`, `x-text`, `:attr`, `@event` | Two-way field value; text; attribute; listener |
| `x-ref="input"`, `this.$refs.input` | Name an element; read it |
| `$dispatch('picked', value)`, `$nextTick`, `$watch` | Send an event; wait for the DOM; react to a change |
| `x-cloak` | Hide until Alpine starts. Needs `[x-cloak] { display: none }` in the CSS |

### Facts that cause bugs

- A method written as an arrow function, `toggle: () => { this.open = !this.open }`, has no
  component `this`. Write `toggle() { this.open = !this.open; }`.
- Alpine must find `picker` when it starts. Register it with `Alpine.data('picker', picker)` in an
  `alpine:init` listener, or put it on `window` in a script that runs **before** the Alpine script.
  Module scripts and `defer` scripts run in document order, so the module goes first.
- Alpine starts components in markup that htmx swaps in. State in the markup that htmx removes is
  lost.
- `x-show` only sets and removes `style.display`. A class such as `hidden`, which sets
  `display: none`, still hides the element when the `x-show` expression is true.

## node:test

```js
import assert from 'node:assert/strict';
import test from 'node:test';

test('the total adds each line', async (t) => {
  t.after(() => cleanUp());
  assert.equal(total([{ price: 10, qty: 3 }]), 30);
  assert.deepEqual(rows(page), ['A', 'B']);
  await assert.rejects(load('bad'), /not found/);
});
```

- `t.mock.fn()` records calls: `fn.mock.calls.length`, `fn.mock.calls[0].arguments`.
- `t.mock.timers.enable({ apis: ['setTimeout'] })` and `t.mock.timers.tick(300)` move time on
  without a wait.
- `node --test --test-name-pattern="total" test/` runs only the tests whose names match. Put the flag
  before the paths.
- A failed assertion prints `expected` and `actual`. The summary lines are `ℹ pass N` and `ℹ fail N`.

## jsdom

- jsdom has no layout. `clientHeight`, `scrollHeight` and `getBoundingClientRect()` return 0. Stub
  them in the test when the code measures.
- jsdom has no `ResizeObserver` or `IntersectionObserver`. Stub them before the page script runs.
- jsdom has no `innerText`. Read `textContent`.
- jsdom does not navigate. Setting `location.href` logs `Not implemented: navigation`.
- jsdom does not run `<script type="module">`. A test helper must load the modules itself, or the
  test imports the module and calls its functions.
- Close each window at the end: `t.after(() => dom.window.close())`. An open window keeps timers
  running, and the test run does not end.
