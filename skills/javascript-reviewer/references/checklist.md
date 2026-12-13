# Review checklist with examples

Each entry shows the defect and the fix.

## Security

### A value put into HTML as a string

```js
// Defect: a product name that holds <img src=x onerror=alert(1)> runs script.
list.innerHTML = items.map((item) => `<li>${item.name}</li>`).join('');

// Fix: build the elements, and set the text.
list.replaceChildren(...items.map((item) => {
  const li = document.createElement('li');
  li.textContent = item.name;
  return li;
}));
```

`outerHTML`, `insertAdjacentHTML`, `document.write` and jQuery's `.html()` have the same defect.
Markup from the server, swapped in by htmx, is the server's job to escape.

### A URL from input

```js
// Defect: next=javascript:alert(1) runs script on click.
link.href = new URLSearchParams(location.search).get('next');

// Fix: accept only a path on this site.
const next = new URL(raw, location.origin);
if (next.origin === location.origin) link.href = next.pathname + next.search;
```

## Bugs

### An Alpine method written as an arrow function

```js
// Defect: `this` is the module scope, not the component. The picker never opens.
export function picker() {
  return { open: false, toggle: () => { this.open = !this.open; } };
}

// Fix
export function picker() {
  return { open: false, toggle() { this.open = !this.open; } };
}
```

### A listener lost after an htmx swap

```js
// Defect: htmx replaces #rows, and the new rows have no listener.
document.querySelector('#rows').querySelectorAll('button')
  .forEach((button) => button.addEventListener('click', remove));

// Fix: listen once, on an element that htmx does not replace.
document.addEventListener('click', (click) => {
  const button = click.target.closest('#rows button');
  if (button) remove(button);
});
```

### A listener or an observer that is never removed

```js
// Defect: each time the component starts, one more listener runs.
init() { window.addEventListener('resize', () => this.measure()); }

// Fix
init() {
  this.onResize = () => this.measure();
  window.addEventListener('resize', this.onResize);
},
destroy() { window.removeEventListener('resize', this.onResize); },
```

### A lost promise

```js
// Defect: if save rejects, nothing shows the error.
button.addEventListener('click', () => { save(form); });

// Fix
button.addEventListener('click', async () => {
  try { await save(form); } catch (error) { showError(form, error.message); }
});
```

### `||` where `??` was meant

```js
const discount = rule.discount || 10;   // Defect: a discount of 0 becomes 10.
const discount = rule.discount ?? 10;   // Fix: only null and undefined become 10.
```

### A changed argument

```js
// Defect: the caller's array is sorted too.
function byName(rows) { return rows.sort((a, b) => a.name.localeCompare(b.name)); }

// Fix
function byName(rows) { return rows.toSorted((a, b) => a.name.localeCompare(b.name)); }
```

### An import the browser cannot load

```js
import { clamp } from 'clamp';      // Defect: a bare name.
import { clamp } from './clamp';    // Defect: no extension.
import { clamp } from './clamp.js'; // Fix
```

## Tests that cannot fail

```js
// Copied markup: still passes after the template renames data-total.
const dom = new JSDOM('<div data-total>0</div>');

// A fixed wait: slow, and fails on a slow machine.
await new Promise((resolve) => setTimeout(resolve, 500));

// A node passed to assert: a failure prints the whole page and can exhaust memory.
assert.equal(page.document.querySelector('li'), expected);
// Fix: assert on the text.
assert.equal(page.document.querySelector('li')?.textContent, 'Blue');
```

To check that a test can fail, name the change to the module that makes it fail. If no change can,
the test is a finding.

## Smells

```html
<!-- Logic in an expression. Move it to a method, and test the method. -->
<span x-text="rows.filter((row) => row.ticked).reduce((sum, row) => sum + row.price, 0)"></span>
<span x-text="tickedTotal()"></span>
```

```js
// fetch where htmx does the same, with less code and the project's headers.
const html = await (await fetch(`/rows?page=${n}`)).text();
document.querySelector('#rows').innerHTML = html;
// Fix
htmx.ajax('GET', `/rows?page=${n}`, { target: '#rows' });
```
