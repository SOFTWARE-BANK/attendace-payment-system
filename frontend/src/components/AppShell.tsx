'use client';

import { ReactNode } from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { CalendarClock, LayoutDashboard, Scale, ScanFace, Settings2, ShieldCheck } from 'lucide-react';
import { cn } from '@/lib/utils';
import { useSession } from '@/hooks/useSession';
import { TransKey, useI18n } from '@/lib/i18n';
import { ROLE_KEY } from '@/lib/api';
import { Badge } from '@/components/ui/badge';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';

const NAV: Array<{ to: string; key: TransKey; icon: typeof LayoutDashboard }> = [
  { to: '/', key: 'nav.dashboard', icon: LayoutDashboard },
  { to: '/checadas', key: 'nav.logs', icon: ScanFace },
  { to: '/jornadas', key: 'nav.daily', icon: CalendarClock },
  { to: '/revision-lft', key: 'nav.review', icon: ShieldCheck },
  { to: '/parametros', key: 'nav.params', icon: Scale },
  { to: '/configuracion', key: 'nav.settings', icon: Settings2 },
];

interface AppShellProps {
  children: ReactNode;
  title: string;
  description?: string;
  actions?: ReactNode;
}

export default function AppShell({ children, title, description, actions }: AppShellProps) {
  const pathname = usePathname();
  const { employees, actor, setActorEmpNo } = useSession();
  const { t } = useI18n();
  const roleLabel = (role?: string) =>
    t((ROLE_KEY[(role ?? 'employee') as keyof typeof ROLE_KEY] ?? 'role.employee') as TransKey);

  return (
    <div className="flex min-h-screen bg-background">
      <aside className="hidden w-60 shrink-0 flex-col border-r border-border bg-sidebar lg:flex">
        <div className="flex h-16 items-center gap-2 border-b border-border px-5">
          <div className="flex h-8 w-8 items-center justify-center rounded-md bg-primary text-primary-foreground">
            <ScanFace className="h-4 w-4" />
          </div>
          <div className="min-w-0 leading-tight">
            <p className="text-sm font-semibold text-sidebar-foreground">{t('app.name')}</p>
            <p className="truncate text-[11px] text-muted-foreground">{t('app.tagline')}</p>
          </div>
        </div>
        <nav className="flex flex-1 flex-col gap-1 p-3">
          {NAV.map((item) => {
            const active = pathname === item.to;
            const Icon = item.icon;
            return (
              <Link
                key={item.to}
                href={item.to}
                className={cn(
                  'flex items-center gap-2.5 rounded-md px-3 py-2 text-sm transition-colors duration-200',
                  active
                    ? 'bg-primary font-medium text-primary-foreground'
                    : 'text-sidebar-foreground hover:bg-accent hover:text-accent-foreground',
                )}
              >
                <Icon className="h-4 w-4 shrink-0" />
                <span className="truncate">{t(item.key)}</span>
              </Link>
            );
          })}
        </nav>
        <div className="space-y-1.5 border-t border-border p-3">
          <p className="px-1 text-[11px] font-medium uppercase tracking-wider text-muted-foreground">
            {t('shell.roleSwitch')}
          </p>
          <Select value={actor?.emp_no ?? ''} onValueChange={setActorEmpNo}>
            <SelectTrigger className="h-9 text-xs">
              <SelectValue placeholder={t('shell.selectActor')} />
            </SelectTrigger>
            <SelectContent>
              {employees.map((e) => (
                <SelectItem key={e.emp_no} value={e.emp_no} className="text-xs">
                  {e.name} · {e.department}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
          <p className="px-1 text-[10px] text-muted-foreground">{t('shell.actorHint')}</p>
        </div>
      </aside>

      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-10 flex h-16 items-center justify-between gap-4 border-b border-border bg-background/95 px-5 backdrop-blur lg:px-8">
          <div className="min-w-0">
            <h1 className="truncate text-lg font-semibold tracking-tight">{title}</h1>
            {description ? <p className="truncate text-xs text-muted-foreground">{description}</p> : null}
          </div>
          <div className="flex shrink-0 items-center gap-3">
            {actions}
            {actor ? (
              <Badge variant="secondary" className="hidden gap-1.5 sm:flex">
                <span className="font-medium">{actor.name}</span>
                <span className="text-muted-foreground">{roleLabel(actor.role)}</span>
              </Badge>
            ) : null}
          </div>
        </header>

        <nav className="flex gap-1 overflow-x-auto border-b border-border px-3 py-2 lg:hidden">
          {NAV.map((item) => {
            const active = pathname === item.to;
            return (
              <Link
                key={item.to}
                href={item.to}
                className={cn(
                  'whitespace-nowrap rounded-md px-3 py-1.5 text-xs transition-colors',
                  active ? 'bg-primary text-primary-foreground' : 'text-muted-foreground hover:bg-accent',
                )}
              >
                {t(item.key)}
              </Link>
            );
          })}
        </nav>

        <main className="flex-1 p-5 lg:p-8">{children}</main>
      </div>
    </div>
  );
}
