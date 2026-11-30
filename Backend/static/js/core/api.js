/* =====================================================================
   api.js — Fetch wrapper for /api/v1/ with CSRF, ApiError, and upload progress
   ===================================================================== */

import { getBootstrap } from "./dom.js";

export class ApiError extends Error {
  constructor(code, message, details = {}, status = 0) {
    super(message || "Request failed.");
    this.name = "ApiError";
    this.code = code || "error";
    this.details = details || {};
    this.status = status;
  }
}

export function getCsrfToken() {
  const match = document.cookie
    .split("; ")
    .find((row) => row.startsWith("csrftoken="));
  return match ? decodeURIComponent(match.split("=")[1]) : "";
}

export async function ensureCsrf() {
  let token = getCsrfToken();
  if (token) return token;
  const base = getBootstrap().apiBase || "/api/v1";
  await fetch(`${base}/auth/csrf`, { credentials: "same-origin" });
  return getCsrfToken();
}

async function parseErrorResponse(res) {
  let payload = null;
  try {
    payload = await res.json();
  } catch {
    payload = null;
  }
  if (payload && payload.error) {
    return new ApiError(
      payload.error.code || "server_error",
      payload.error.message || `Request failed (${res.status}).`,
      payload.error.details || {},
      res.status
    );
  }
  return new ApiError(
    res.status >= 500 ? "server_error" : "request_failed",
    `Request failed (${res.status}).`,
    {},
    res.status
  );
}

async function request(method, path, { params, body, isRetry = false } = {}) {
  const base = getBootstrap().apiBase || "/api/v1";
  let url = `${base}${path}`;
  if (params && typeof params === "object") {
    const sp = new URLSearchParams();
    for (const [k, v] of Object.entries(params)) {
      if (v !== undefined && v !== null && v !== "") sp.set(k, String(v));
    }
    const qsStr = sp.toString();
    if (qsStr) url += `?${qsStr}`;
  }

  const headers = { Accept: "application/json" };
  const isUnsafe = !["GET", "HEAD", "OPTIONS"].includes(method.toUpperCase());
  if (isUnsafe) {
    headers["X-CSRFToken"] = await ensureCsrf();
  }

  const init = {
    method,
    credentials: "same-origin",
    headers,
  };

  if (body !== undefined) {
    headers["Content-Type"] = "application/json";
    init.body = JSON.stringify(body);
  }

  let res;
  try {
    res = await fetch(url, init);
  } catch (networkErr) {
    if (!isRetry && method.toUpperCase() === "GET") {
      return request(method, path, { params, body, isRetry: true });
    }
    throw new ApiError(
      "offline",
      "Network error. Please check your connection and try again.",
      {},
      0
    );
  }

  if (res.status === 401) {
    const publicPages = ["landing", "login", "register"];
    const page = getBootstrap().page;
    if (!publicPages.includes(page)) {
      const next = encodeURIComponent(window.location.pathname + window.location.search);
      window.location.assign(`/login/?next=${next}`);
    }
    throw await parseErrorResponse(res);
  }

  if (!res.ok) {
    throw await parseErrorResponse(res);
  }

  if (res.status === 204) return null;
  const contentType = res.headers.get("content-type") || "";
  if (contentType.includes("application/json")) {
    return res.json();
  }
  return res.text();
}

export const api = {
  get: (path, params) => request("GET", path, { params }),
  post: (path, body) => request("POST", path, { body }),
  patch: (path, body) => request("PATCH", path, { body }),
  del: (path) => request("DELETE", path),
  upload: async (path, formData, onProgress) => {
    const base = getBootstrap().apiBase || "/api/v1";
    const csrf = await ensureCsrf();
    return new Promise((resolve, reject) => {
      const xhr = new XMLHttpRequest();
      xhr.open("POST", `${base}${path}`);
      xhr.withCredentials = true;
      xhr.setRequestHeader("X-CSRFToken", csrf);
      xhr.setRequestHeader("Accept", "application/json");
      if (onProgress && xhr.upload) {
        xhr.upload.onprogress = (evt) => {
          if (evt.lengthComputable) {
            onProgress(Math.round((evt.loaded / evt.total) * 100));
          }
        };
      }
      xhr.onload = () => {
        let data = null;
        try {
          data = JSON.parse(xhr.responseText || "null");
        } catch {
          data = null;
        }
        if (xhr.status >= 200 && xhr.status < 300) {
          resolve(data);
        } else if (data && data.error) {
          reject(
            new ApiError(
              data.error.code,
              data.error.message,
              data.error.details,
              xhr.status
            )
          );
        } else {
          reject(new ApiError("upload_failed", `Upload failed (${xhr.status}).`, {}, xhr.status));
        }
      };
      xhr.onerror = () => {
        reject(new ApiError("offline", "Network error during upload.", {}, 0));
      };
      xhr.send(formData);
    });
  },
};
