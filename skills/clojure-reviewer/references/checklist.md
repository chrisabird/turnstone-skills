# Review checklist with examples

Each entry shows the defect and the fix.

## Bugs

### A side effect inside a lazy function

```clojure
;; Defect: map is lazy. If nothing reads the result, no row is saved.
(defn save-all! [rows] (map db/insert! rows) :ok)

;; Fix
(defn save-all! [rows] (run! db/insert! rows) :ok)
```

`for`, `filter`, `remove`, `keep`, `mapcat` and `concat` are lazy too.

### A lazy sequence escapes `with-open`

```clojure
;; Defect: the reader is closed before line-seq is read.
(defn lines [f] (with-open [r (io/reader f)] (line-seq r)))

;; Fix: realise the sequence inside with-open.
(defn lines [f] (with-open [r (io/reader f)] (vec (line-seq r))))
```

The same applies to `binding`: a lazy sequence realised outside `binding` sees the old value.

### `contains?` on a vector

```clojure
(contains? [:a :b] :a)   ;=> false - it checks index :a, not the value
(some #{:a} [:a :b])     ;=> :a
```

### `nil` where a value is assumed

```clojure
(name (:status order))   ; throws NullPointerException when :status is missing
(some-> order :status name)
```

### `cond` with no default

```clojure
;; Returns nil for :refunded, and the caller writes nil to the database.
(cond (= s :paid) "P" (= s :open) "O")
```

### Side effect in `swap!`

```clojure
;; Defect: swap! can retry, so the email is sent twice.
(swap! state (fn [s] (send-email! s) (assoc s :sent true)))
```

### A failure turned into `nil`

```clojure
;; Defect: a network failure and "no customer" look the same to the caller.
(defn customer [id]
  (try (http/get (url id)) (catch Exception _ nil)))
```

### Numbers

```clojure
(= 1 1.0)    ;=> false
(/ 7 2)      ;=> 7/2, not 3
(quot 7 2)   ;=> 3
```

## Tests that cannot fail

```clojure
;; No assertion.
(deftest totals-test (sut/order-total lines))

;; Always true: a map is truthy.
(deftest totals-test (is (sut/order-summary lines)))

;; The expected value comes from the code under test.
(deftest totals-test (is (= (sut/order-total lines) (sut/order-total lines))))

;; The stub replaces the function under test.
(deftest totals-test
  (with-redefs [sut/order-total (constantly 30)]
    (is (= 30 (sut/order-total lines)))))
```

To check that a test can fail, name the change to `src/` that makes it fail. If no change can, the
test is a finding.

## Smells

- `(defn f [] (def x 1) ...)` - a `def` inside a function creates a global var on each call.
- `(defprotocol Store ...)` with one `defrecord` - a function over a map is sufficient.
- `(:require [x :refer :all])` or `(use 'x)` - a reader cannot see where a name comes from.
- A long `let` with ten bindings - split it into named functions.
