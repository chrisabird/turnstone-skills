# Common Clojure exceptions and their causes

Find the message in the root cause. Each entry gives the usual causes, in order of how often they
happen, and how to confirm each.

## `class X cannot be cast to class clojure.lang.IFn`

A value that is not a function is called as a function.

- Extra brackets: `((inc 1))` calls `2`.
- A map, a set, a vector or a keyword can be called. A number, a string or a boolean cannot.
  Calling `nil` throws `Can't call nil` instead.
- A local name hides a function: `(let [count 3] (count xs))`.

Confirm: read the form at the line of the first project frame. Count the brackets around the call.

## `Cannot invoke "Object.getClass()" because "x" is null` / `NullPointerException`

A `nil` reached Java interop or arithmetic.

- `(+ nil 1)`, `(inc nil)`, `(.toUpperCase nil)`, `(name nil)`.
- A map lookup returned `nil` because the key is different: `:customer-id` against `:customer_id`,
  or a string key against a keyword key.

Confirm: `prn` the value just before the line that throws.

## `Wrong number of args (N) passed to: ns/f`

- The definition changed and a caller did not.
- A function passed to `map`, `reduce` or `swap!` takes the wrong number of arguments. `reduce`
  calls it with 2. `swap!` calls it with the current value plus each extra argument.
- `#(...)` with `%` and `%2` takes 2 arguments. `#(...)` with no `%` takes 0.

Confirm: `search` for the function name and compare each call with the argument vector.

## `Don't know how to create ISeq from: X`

A single value was passed where a collection was expected.

- `(map inc 5)`, `(first :a)`.
- A function returned a map where the caller expected a list of maps.
- `(apply f x)` where `x` is not a collection.

## `Unable to resolve symbol: foo in this context`

- The namespace that defines `foo` is not in `:require`.
- A typo in the name or in the alias.
- `foo` is defined lower in the same file. Clojure reads top to bottom. Move it up, or use
  `declare`.

## `No such var: alias/foo`

The namespace is required, but it has no public `foo`: a typo, a `defn-`, or the function was renamed.

## `Could not locate my_app/orders__init.class, my_app/orders.clj or my_app/orders.cljc on classpath`

- The file path and the namespace disagree. `my-app.orders` must be in `my_app/orders.clj`.
- The directory is not in `:paths` (deps.edn) or `:source-paths` (project.clj). Tests often need
  the `:test` alias for `test/` to be on the classpath.

## `EOF while reading, starting at line N` / `Unmatched delimiter: )`

Unbalanced brackets. Run the bracket check script. The form that starts at line N is the one that is
not closed.

## `Syntax error macroexpanding clojure.core/let` / `Call to clojure.core/defn did not conform to spec`

The shape of a special form is wrong.

- A `let` or `loop` binding vector with an odd number of forms.
- `defn` with the docstring after the argument vector.
- A destructuring form that is not a vector or a map.

Read the `-- Spec failed --` part. It quotes the form and says which part is wrong.

## `StackOverflowError`

- A function calls itself in a position that is not the tail. Use `recur` or `loop`.
- Many nested `concat` calls on a lazy sequence built in a loop. Use `into` or `vec` at each step.

## `IllegalArgumentException: No matching clause: X`

A `case` has no clause for `X` and no default. Add the clause, or a default as the last form.

## `IllegalArgumentException: Duplicate key: k`

A map literal or `case` has the same key twice.

## `ExceptionInfo` with a message the project wrote

Read `ex-data` in the trace or the test output. The project threw it on purpose. `search` for the
message to find where.
