import { useEffect, useState } from "react";
export function usePlayback(length: number) {
  const [frame, setFrame] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);
  useEffect(() => {
    if (!playing || frame >= length) return;
    const timer = setTimeout(() => {
      setFrame(frame + 1);
      if (frame + 1 === length) setPlaying(false);
    }, 1400 / speed);
    return () => clearTimeout(timer);
  }, [frame, length, playing, speed]);
  function toggle() {
    if (frame === length) setFrame(0);
    setPlaying((v) => !v);
  }
  function replay() {
    setFrame(0);
    setPlaying(true);
  }
  function seek(n: number) {
    setPlaying(false);
    setFrame(Math.max(0, Math.min(length, n)));
  }
  return { frame, playing, speed, setSpeed, toggle, replay, seek };
}
