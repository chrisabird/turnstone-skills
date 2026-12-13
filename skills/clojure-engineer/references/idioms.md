# Clojure idioms

Each entry gives the form to write and the form to avoid.

## Maps

| Write | Not |
| --- | --- |
| `(get m :k default)` | `(if (contains? m :k) (:k m) default)` |
| `(update m :n inc)` | `(assoc m :n (inc (:n m)))` |
| `(update-in m [:a :b] conj x)` | nested `assoc` and `get` |
| `(select-keys m [:a :b])` | `{:a (:a m) :b (:b m)}` |
| `(update-vals m f)` (Clojure 1.11+) | `(into {} (map (fn [[k v]] [k (f v)]) m))` |
| `(merge defaults opts)` | a chain of `if` for each default |

## Sequences

| Write | Not |
| --- | --- |
| `(seq coll)` to test "not empty" | `(not (empty? coll))` |
| `(some #(when (pred %) %) coll)` or `(first (filter pred coll))` | a `loop` that searches |
| `(group-by :status orders)` | a `reduce` that builds the same map |
| `(frequencies xs)` | a `reduce` that counts |
| `(keep f coll)` | `(remove nil? (map f coll))` |
| `(run! println xs)` or `doseq` | `(map println xs)` - it is lazy, so nothing prints unless something reads the result |

`contains?` checks a **key**, not a value. On a vector, `(contains? [10 20] 1)` is `true` because index
1 exists. To find a value, use `(some #{20} [10 20])`.

## Conditionals

| Write | Not |
| --- | --- |
| `(when x ...)` | `(if x (do ...) nil)` |
| `(if-let [v (f)] ... )` | `(let [v (f)] (if v ...))` |
| `(cond ... :else default)` | a `cond` with no `:else`, which returns `nil` |
| `(case k :a 1 :b 2 0)` for constants | `(cond (= k :a) 1 (= k :b) 2 :else 0)` |
| `(condp = x ...)` | a `case` on values that are not literals - `case` does not evaluate its tests |

## Functions

- Multi-arity for an optional argument:
  ```clojure
  (defn fetch
    ([id] (fetch id {}))
    ([id opts] ...))
  ```
- `recur` only in tail position. For a deep tree, use `tree-seq` or `clojure.walk`.
- A `def` belongs at the top level, never inside a `defn`.
- `defn-` for a private function.
- A docstring goes before the argument vector: `(defn f "Does x." [a] ...)`.

## Errors

- Throw data: `(throw (ex-info "Order has no lines" {:order-id id}))`.
- Read it back: `(ex-data e)`.
- Do not catch `Exception` and return `nil`. A caller cannot tell a failure from no value.

## State

- One `atom` for each piece of state that changes. `swap!` with a pure function.
- The function in `swap!` can run more than once. Never put a side effect in it.
- Dynamic vars (`binding`) do not cross to a lazy sequence that you realise later, or to another
  thread unless you use `bound-fn`.

## Numbers

- `(= 1 1.0)` is `false`. `(== 1 1.0)` is `true`.
- Integer division gives a ratio: `(/ 1 3)` is `1/3`. Use `quot` for whole numbers, and `bigdec`
  for money.

## Namespaces

```clojure
(ns my-app.orders
  (:require
   [clojure.string :as str]
   [my-app.db :as db])
  (:import
   (java.time Instant)))
```

- Alias with `:as`. Use `:refer` only for a few names that a reader knows, such as `deftest` and `is`.
- Never `:refer :all` or `(use ...)`.
