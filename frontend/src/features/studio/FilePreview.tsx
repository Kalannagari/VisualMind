"use client";
import { useEffect, useState } from "react";
import Image from "next/image";

export function FilePreview({ file }: { file: File }) {
  const [preview, setPreview] = useState("");
  const isText = file.type === "text/plain";
  const isImage = ["image/png", "image/jpeg"].includes(file.type);
  useEffect(() => {
    const reader = new FileReader();
    reader.onload = () => setPreview(String(reader.result));
    if (isText) reader.readAsText(file.slice(0, 600));
    else if (isImage && file.size <= 5 * 1024 * 1024)
      reader.readAsDataURL(file);
    return () => reader.abort();
  }, [file, isText, isImage]);
  if (isText) return <pre className="file-text">{preview}</pre>;
  if (isImage && preview.startsWith("data:image/"))
    return (
      <Image
        unoptimized
        className="file-preview"
        src={preview}
        width={160}
        height={120}
        style={{ objectFit: "contain" }}
        alt={"Preview of " + file.name}
      />
    );
  return (
    <p>
      {file.name} · {Math.ceil(file.size / 1024)} KB
    </p>
  );
}
