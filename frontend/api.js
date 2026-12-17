export const demo = new URLSearchParams(location.search).has("demo");
const base =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1";
export async function request(
  path,
  params = {},
  body,
  method = body ? "POST" : "GET",
) {
  if (demo) {
    if (method !== "GET" && path != "/trades/preview")
      throw Error("Demo mode is read-only.");
    const { mock } = await import("./demo");
    return mock(path, params, body);
  }
  const query = new URLSearchParams(
    Object.entries(params).filter(([, v]) => v !== "" && v != null),
  );
  const r = await fetch(base + path + "?" + query, {
    method,
    signal: AbortSignal.timeout(12000),
    ...(body
      ? {
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(body),
        }
      : {}),
  });
  const result = await r.json().catch(() => null);
  if (!r.ok) {
    const d = result?.detail;
    const error = new Error(
      Array.isArray(d)
        ? d.map((x) => x.loc.slice(1).join(".") + " — " + x.msg).join(" • ")
        : typeof d === "string"
          ? d
          : r.status === 404
            ? "Record not found"
            : "Request failed (" + r.status + ")",
    );
    error.status = r.status;
    throw error;
  }
  return result;
}
