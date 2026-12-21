'use client';

import { ReactNode, useEffect, useState } from 'react';
import { Toaster } from '@/components/ui/sonner';
import { SessionProvider } from '@/hooks/useSession';

/**
 * Proveedores del lado del cliente. Las pantallas dependen del navegador (persona elegida,
 * fecha local), así que se pintan después de montar para evitar diferencias con el servidor.
 */
export default function Providers({ children }: { children: ReactNode }) {
  const [mounted, setMounted] = useState(false);
  useEffect(() => setMounted(true), []);
  if (!mounted) return null;
  return (
    <SessionProvider>
      {children}
      <Toaster position="top-right" richColors />
    </SessionProvider>
  );
}
