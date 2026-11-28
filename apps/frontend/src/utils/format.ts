/** Format a price in Moroccan dirhams, e.g. 3,500 DH. */
export const formatDH = (n: number) => `${Math.round(n).toLocaleString('en-US')} DH`
