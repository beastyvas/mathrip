import { getSettings } from "./settings";

/** Short synthesized cues. Safari has no vibration API, so sound + motion stand in for haptics. */
let ctx: AudioContext | null = null;

function audio(): AudioContext | null {
  if (typeof window === "undefined" || !("AudioContext" in window)) return null;
  ctx ??= new AudioContext();
  if (ctx.state === "suspended") void ctx.resume();
  return ctx;
}

function tone(freqs: number[], dur = 0.09, gap = 0.07, type: OscillatorType = "sine", vol = 0.08) {
  if (getSettings().muted) return;
  const ac = audio();
  if (!ac) return;
  freqs.forEach((f, i) => {
    const t = ac.currentTime + i * gap;
    const osc = ac.createOscillator();
    const gain = ac.createGain();
    osc.type = type;
    osc.frequency.value = f;
    gain.gain.setValueAtTime(0, t);
    gain.gain.linearRampToValueAtTime(vol, t + 0.01);
    gain.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    osc.connect(gain).connect(ac.destination);
    osc.start(t);
    osc.stop(t + dur + 0.02);
  });
}

export const sounds = {
  correct: () => tone([660, 880], 0.12, 0.08),
  incorrect: () => tone([220, 196], 0.14, 0.09, "triangle", 0.06),
  tap: () => tone([520], 0.04, 0, "sine", 0.03),
  complete: () => tone([523, 659, 784, 1047], 0.16, 0.09),
};
