import { BACKEND_URL } from '$lib/api';
import type { RequestHandler } from './$types';

export const GET: RequestHandler = async ({ fetch }) => {
  try {
    const response = await fetch(`${BACKEND_URL}/sitemap.xml`, {
      headers: {
        'Accept': 'application/xml'
      }
    });

    if (!response.ok) {
      return new Response('Sitemap not found', { status: 404 });
    }

    const body = await response.text();

    return new Response(body, {
      headers: {
        'Content-Type': 'application/xml; charset=utf-8',
        'Cache-Control': 'public, max-age=0, s-maxage=3600'
      }
    });
  } catch (error) {
    console.error('Error fetching sitemap:', error);
    return new Response('Sitemap temporarily unavailable', { status: 503 });
  }
};