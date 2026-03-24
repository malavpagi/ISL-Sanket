export function getStatusConfig(isCameraOn, isTranslating) {
  if (!isCameraOn)     return { label: "Camera Off",  cls: "red",  pulse: false };
  if (isTranslating)   return { label: "Translating", cls: "green", pulse: true };
  return               { label: "Camera Ready", cls: "blue", pulse: false };
}

export function getCardGlow(isCameraOn, isTranslating) {
  if (isTranslating) return "glow-green";
  if (isCameraOn)    return "glow-blue";
  return "";
}