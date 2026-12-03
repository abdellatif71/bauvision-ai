export function isAuthenticated(): boolean {
  return Boolean(localStorage.getItem('bauvision_access_token'))
}

export function getAuthToken(): string | null {
  return localStorage.getItem('bauvision_access_token')
}
