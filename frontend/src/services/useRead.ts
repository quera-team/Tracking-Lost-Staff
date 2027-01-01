import { useCallback, useEffect, useRef, useState } from "react";
import { ServiceError, errorCode } from "./contracts";

type State<T> =
  | { loading: true }
  | { loading: false; error: ReturnType<typeof errorCode>; requestId?: string }
  | { loading: false; data: T };

// Only the latest request for this mounted screen may update it.
export function useRead<T>(query: () => Promise<T>, onExpired: () => void) {
  const [state, setState] = useState<State<T>>({ loading: true });
  const sequence = useRef(0);
  const retry = useCallback(async () => {
    const id = ++sequence.current;
    setState({ loading: true });
    try {
      const data = await query();
      if (id === sequence.current) setState({ loading: false, data });
    } catch (error) {
      if (id !== sequence.current) return;
      const code = errorCode(error);
      if (code === "EXPIRED") onExpired();
      else
        setState({
          loading: false,
          error: code,
          requestId: error instanceof ServiceError ? error.requestId : undefined,
        });
    }
  }, [query, onExpired]);
  useEffect(() => {
    void retry();
    return () => {
      sequence.current++;
    };
  }, [retry]);
  return { state, retry };
}
