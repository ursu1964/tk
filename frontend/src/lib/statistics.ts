export function mean(values: number[]): number {
  if (values.length === 0) return 0;
  return values.reduce((total, value) => total + value, 0) / values.length;
}

export function median(values: number[]): number {
  if (values.length === 0) return 0;
  const sorted = [...values].sort((a, b) => a - b);
  const middle = Math.floor(sorted.length / 2);
  if (sorted.length % 2 === 0) {
    return (sorted[middle - 1] + sorted[middle]) / 2;
  }
  return sorted[middle];
}

export function variance(values: number[]): number {
  if (values.length < 2) return 0;
  const avg = mean(values);
  return values.reduce((total, value) => total + (value - avg) ** 2, 0) / (values.length - 1);
}

export function stddev(values: number[]): number {
  return Math.sqrt(variance(values));
}

export function confidenceInterval95(values: number[]): { lower: number; upper: number } {
  if (values.length === 0) return { lower: 0, upper: 0 };
  const avg = mean(values);
  const spread = values.length > 1 ? 1.96 * (stddev(values) / Math.sqrt(values.length)) : 0;
  return { lower: avg - spread, upper: avg + spread };
}

export function outlierCount(values: number[]): number {
  if (values.length < 4) return 0;
  const avg = mean(values);
  const spread = stddev(values);
  if (spread === 0) return 0;
  return values.filter((value) => Math.abs((value - avg) / spread) > 2).length;
}

export function approxPValue(sampleA: number[], sampleB: number[]): number {
  if (sampleA.length === 0 || sampleB.length === 0) return 1;
  const meanA = mean(sampleA);
  const meanB = mean(sampleB);
  const varA = variance(sampleA);
  const varB = variance(sampleB);
  const denom = Math.sqrt(varA / sampleA.length + varB / sampleB.length) || 1;
  const z = Math.abs((meanA - meanB) / denom);
  const p = Math.exp(-0.717 * z - 0.416 * z ** 2);
  return Math.max(0, Math.min(1, p));
}
