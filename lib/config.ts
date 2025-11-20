export const config = {
  packQueryType: (process.env.PACK_QUERY_TYPE || 'both') as 'users' | 'gallery' | 'both',
  tuneType: (process.env.NEXT_PUBLIC_TUNE_TYPE || 'packs') as 'packs' | 'tune',
  stripeEnabled: process.env.NEXT_PUBLIC_STRIPE_IS_ENABLED === 'true',
  deploymentUrl: process.env.DEPLOYMENT_URL,
} as const;

function isVercelPreviewUrl(url: string): boolean {
  return url.includes('.vercel.app') &&
    (url.includes('-git-') ||
     url.match(/-[a-f0-9]{8,}\.vercel\.app/i) !== null);
}

export function validateConfig() {
  const validPackQueryTypes = ['users', 'gallery', 'both'];
  const validTuneTypes = ['packs', 'tune'];

  if (!validPackQueryTypes.includes(config.packQueryType)) {
    throw new Error(`Invalid PACK_QUERY_TYPE: ${config.packQueryType}`);
  }

  if (!validTuneTypes.includes(config.tuneType)) {
    throw new Error(`Invalid NEXT_PUBLIC_TUNE_TYPE: ${config.tuneType}`);
  }

  if (typeof config.stripeEnabled !== 'boolean') {
    throw new Error('Invalid NEXT_PUBLIC_STRIPE_IS_ENABLED value');
  }

  // Warn about preview URLs but don't block deployment
  if (config.deploymentUrl && isVercelPreviewUrl(config.deploymentUrl)) {
    console.warn(
      'Warning: Preview URLs may not work reliably for webhooks.\n' +
      'For production use, consider setting DEPLOYMENT_URL to either:\n' +
      '1. Your production domain (e.g., your-app.com)\n' +
      '2. A stable Vercel production URL (e.g., your-app.vercel.app)\n' +
      '3. For local development, use ngrok (e.g., your-tunnel.ngrok.io)'
    );
  }
}


