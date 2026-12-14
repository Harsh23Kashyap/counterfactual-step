export function unpack(columns, values) {
  const result = {};
  columns.forEach((path, index) => {
    const keys = path.split(".");
    let node = result;
    for (const key of keys.slice(0, -1)) node = node[key] ??= {};
    node[keys.at(-1)] = values[index];
  });
  return result;
}
export function softplus(x) {
  return Math.max(x, 0) + Math.log1p(Math.exp(-Math.abs(x)));
}
export function selectedRisk(row, p) {
  if (!Number.isFinite(p) || p <= 0 || p >= 1)
    throw new RangeError("Population outside this desk");
  const result = {};
  for (const key of ["source", "candidate", "two_newton", "exact_summary"])
    result[key] = row.noise_expected_softplus[key] - p * row.means[key];
  result.noiseless_exact =
    softplus(row.means.exact_summary) - p * row.means.exact_summary;
  return result;
}
export function normalDensity(x, mean, sigma) {
  if (!(sigma > 0)) return null;
  return (
    Math.exp(-0.5 * ((x - mean) / sigma) ** 2) /
    (sigma * Math.sqrt(2 * Math.PI))
  );
}
