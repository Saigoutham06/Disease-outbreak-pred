/**
 * Multi-Format Surveillance Export API Client and download handlers.
 */

import { API_BASE_URL, getStoredToken } from './client';

export async function downloadExportFile(
  endpoint: string,
  filename: string,
  mimeType: string
): Promise<void> {
  const url = `${API_BASE_URL}${endpoint}`;
  const token = getStoredToken();
  const headers: Record<string, string> = token ? { Authorization: `Bearer ${token}` } : {};

  const response = await fetch(url, { headers });
  if (!response.ok) {
    throw new Error(`Export download failed with status ${response.status}`);
  }

  const blob = await response.blob();
  const blobUrl = window.URL.createObjectURL(new Blob([blob], { type: mimeType }));
  const link = document.createElement('a');
  link.href = blobUrl;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  window.URL.revokeObjectURL(blobUrl);
}

export async function openPrintableBulletin(): Promise<void> {
  const url = `${API_BASE_URL}/api/export/bulletin`;
  const token = getStoredToken();
  const headers: Record<string, string> = token ? { Authorization: `Bearer ${token}` } : {};

  const response = await fetch(url, { headers });
  if (!response.ok) {
    throw new Error(`Failed to load surveillance bulletin (${response.status})`);
  }

  const html = await response.text();
  const bulletinWindow = window.open('', '_blank');
  if (bulletinWindow) {
    bulletinWindow.document.write(html);
    bulletinWindow.document.close();
  }
}

export async function downloadCasesCsv(): Promise<void> {
  return downloadExportFile('/api/export/csv', 'smop_surveillance_data.csv', 'text/csv');
}

export async function downloadSurveillanceJson(): Promise<void> {
  return downloadExportFile('/api/export/json', 'smop_surveillance_record.json', 'application/json');
}
