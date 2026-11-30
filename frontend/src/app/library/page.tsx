"use client";
import Link from "next/link";
import { useState, useEffect } from "react";
import { api, type Brief } from "@/lib/api";
export default function Library() {
  const [offset, setOffset] = useState(0),
    [rows, setRows] = useState<Brief[]>([]),
    [more, setMore] = useState(false),
    [error, setError] = useState(""),
    [loading, setLoading] = useState(true),
    [refresh, setRefresh] = useState(0);
  useEffect(() => {
    let active = true;
    api<{ items: Brief[]; has_more: boolean }>(
      "/lessons?limit=12&offset=" + offset,
    )
      .then((data) => {
        if (active) {
          setRows(data.items);
          setMore(data.has_more);
          setError("");
        }
      })
      .catch((e) => {
        if (active) setError(e.message);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [offset, refresh]);
  async function remove(id: string) {
    if (!confirm("Delete this lesson and its conversation?")) return;
    try {
      await api("/lessons/" + id, { method: "DELETE" });
      if (rows.length === 1 && offset) setOffset(Math.max(0, offset - 12));
      else setRefresh((v) => v + 1);
    } catch (e) {
      setError((e as Error).message);
    }
  }
  return (
    <main>
      <h1>Your library</h1>
      {error ? (
        <p role="alert">
          {error} <Link href="/account">Open account</Link>
        </p>
      ) : loading ? (
        <p>Loading lessons…</p>
      ) : (
        <>
          {rows.length === 0 && (
            <p>
              No saved lessons yet. <Link href="/">Start a lesson</Link>
            </p>
          )}
          {rows.map((row) => (
            <article className="panel" key={row.id}>
              <h2>
                <Link href={"/learn?id=" + row.id}>{row.title}</Link>
              </h2>
              <p>
                {row.level} · {row.status.toLowerCase()}
              </p>
              <button className="secondary" onClick={() => remove(row.id)}>
                Delete
              </button>
            </article>
          ))}
          <div className="controls">
            <button disabled={!offset} onClick={() => setOffset(offset - 12)}>
              Previous
            </button>
            <button disabled={!more} onClick={() => setOffset(offset + 12)}>
              Next
            </button>
          </div>
        </>
      )}
    </main>
  );
}
