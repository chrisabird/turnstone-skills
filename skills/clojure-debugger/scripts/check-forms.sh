#!/usr/bin/env bash
# Check that each Clojure file reads: balanced brackets and valid syntax.
# Reports syntax errors only, not lint warnings.
# Uses clj-kondo when it is installed, else the Clojure reader.
# Usage: bash check-forms.sh FILE...
set -u
if [ $# -eq 0 ]; then
  echo "usage: bash check-forms.sh FILE..." >&2
  exit 2
fi

if command -v clj-kondo >/dev/null 2>&1; then
  clj-kondo --config '{:linters ^:replace {:syntax {:level :error}}}' --lint "$@"
  # clj-kondo exits 3 when it finds an error.
  if [ $? -ge 3 ]; then
    echo "FIX THE ERRORS ABOVE BEFORE ANY OTHER STEP."
    exit 1
  fi
  exit 0
fi

if ! command -v clojure >/dev/null 2>&1; then
  echo "Neither clj-kondo nor clojure is on PATH. Install clj-kondo." >&2
  exit 2
fi

read -r -d '' CHECK <<'EOF'
(let [resolver (reify clojure.lang.LispReader$Resolver
                 (currentNS [_] 'user)
                 (resolveClass [_ s] s)
                 (resolveAlias [_ s] s)
                 (resolveVar [_ s] s))
      files (clojure.string/split-lines (System/getenv "CHECK_FORMS_FILES"))
      failed (atom false)]
  (doseq [f files]
    (with-open [r (clojure.lang.LineNumberingPushbackReader.
                   (clojure.java.io/reader f))]
      (binding [*reader-resolver* resolver
                *default-data-reader-fn* (fn [_ v] v)]
        (try
          (loop [n 0]
            (when-not (= ::eof (read {:eof ::eof :read-cond :allow} r))
              (recur (inc n))))
          (println f "OK")
          (catch Exception e
            (reset! failed true)
            (println (str f ":" (.getLineNumber r) ": error: "
                          (ex-message (or (ex-cause e) e)))))))))
  (when @failed
    (println "FIX THE ERRORS ABOVE BEFORE ANY OTHER STEP.")
    (System/exit 1)))
EOF

CHECK_FORMS_FILES="$(printf '%s\n' "$@")" \
  clojure -M -e "(require 'clojure.string)" -e "$CHECK"
