/** @type {import('next').NextConfig} */
const backend = process.env.BACKEND_URL || 'http://127.0.0.1:8000';

const nextConfig = {
  reactStrictMode: true,
  poweredByHeader: false,
  // El navegador llama a /api/... en el mismo origen; Next.js lo reenvía al backend FastAPI.
  // En producción lo hace Nginx (documento §9.2) y esta regla no se usa.
  async rewrites() {
    return [{ source: '/api/:path*', destination: `${backend}/api/:path*` }];
  },
};

export default nextConfig;
