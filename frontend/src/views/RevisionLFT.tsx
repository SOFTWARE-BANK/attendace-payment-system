'use client';

import { Fragment, useCallback, useEffect, useMemo, useState } from 'react';
import {
  AlertOctagon,
  AlertTriangle,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  ChevronUp,
  Database,
  Info,
  Loader2,
  RefreshCw,
  Scale,
  Search,
} from 'lucide-react';
import { toast } from 'sonner';
import AppShell from '@/components/AppShell';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Badge } from '@/components/ui/badge';
import { Skeleton } from '@/components/ui/skeleton';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import {
  ApiError,
  LegalAlert,
  LegalReview,
  Severity,
  apiError,
  callApi,
  mondayOf,
  shiftDays,
  todayISO,
} from '@/lib/api';
import { useI18n } from '@/lib/i18n';

/** La reforma aplica desde 2027: si hoy es antes, se abre la primera semana de 2027. */
const FIRST_WEEK_2027 = '2027-01-04';

const SEVERITY_ORDER: Severity[] = ['incumplimiento', 'advertencia', 'info'];

function severityVariant(severity: Severity): 'destructive' | 'default' | 'secondary' {
  if (severity === 'incumplimiento') return 'destructive';
  if (severity === 'advertencia') return 'default';
  return 'secondary';
}

function SeverityIcon({ severity }: { severity: Severity }) {
  if (severity === 'incumplimiento') return <AlertOctagon className="h-3.5 w-3.5 text-destructive" />;
  if (severity === 'advertencia') return <AlertTriangle className="h-3.5 w-3.5 text-amber-600" />;
  return <Info className="h-3.5 w-3.5 text-muted-foreground" />;
}

function initialWeek(): string {
  const monday = mondayOf(todayISO());
  return monday < FIRST_WEEK_2027 ? FIRST_WEEK_2027 : monday;
}

const WEEKDAYS = ['lun', 'mar', 'mié', 'jue', 'vie', 'sáb', 'dom'];

const DATE_FMT = new Intl.DateTimeFormat('es-MX', { day: 'numeric', month: 'short' });
const DATE_FMT_YEAR = new Intl.DateTimeFormat('es-MX', { day: 'numeric', month: 'short', year: 'numeric' });

function fmtDate(iso: string, withYear = false): string {
  return (withYear ? DATE_FMT_YEAR : DATE_FMT).format(new Date(`${iso}T00:00:00`));
}

export default function RevisionLFT() {
  const { t, fmtMinutes, fmtCount, fmtPeople } = useI18n();
  const [week, setWeek] = useState(initialWeek);
  const [review, setReview] = useState<LegalReview | null>(null);
  const [missingYear, setMissingYear] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [seeding, setSeeding] = useState(false);
  const [expanded, setExpanded] = useState<Set<string>>(new Set());

  const load = useCallback(
    async (target: string) => {
      setLoading(true);
      setMissingYear(null);
      try {
        const result = await callApi<LegalReview>('/api/v1/legal/review', 'POST', { week_start: target });
        setReview(result);
      } catch (e) {
        setReview(null);
        if (e instanceof ApiError && e.status === 422) {
          setMissingYear(apiError(e));
        } else {
          toast.error(apiError(e, t('rev.loadFail')));
        }
      } finally {
        setLoading(false);
      }
    },
    [t],
  );

  useEffect(() => {
    void load(week);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const goTo = (target: string) => {
    const monday = mondayOf(target);
    setWeek(monday);
    setExpanded(new Set());
    void load(monday);
  };

  const seedWeek = async () => {
    setSeeding(true);
    try {
      const end = shiftDays(week, 6);
      const seeded = await callApi<{ inserted: number }>('/api/v1/attendance/seed_demo_logs', 'POST', {
        days: 7,
        end_date: end,
      });
      await callApi('/api/v1/attendance/settle_range', 'POST', { period_start: week, period_end: end });
      toast.success(t('rev.seedOk'), { description: t('rev.seedOkDesc', { n: fmtCount(seeded.inserted) }) });
      await load(week);
    } catch (e) {
      toast.error(apiError(e, t('rev.seedFail')));
    } finally {
      setSeeding(false);
    }
  };

  const toggle = (empNo: string) =>
    setExpanded((prev) => {
      const next = new Set(prev);
      if (next.has(empNo)) next.delete(empNo);
      else next.add(empNo);
      return next;
    });

  const allAlerts = useMemo(() => {
    const rows: Array<LegalAlert & { employee_name: string; emp_no: string }> = [];
    (review?.employees ?? []).forEach((e) =>
      e.alerts
        .filter((a) => a.severity !== 'info')
        .forEach((a) => rows.push({ ...a, employee_name: e.employee_name, emp_no: e.emp_no })),
    );
    return rows.sort(
      (a, b) => SEVERITY_ORDER.indexOf(a.severity) - SEVERITY_ORDER.indexOf(b.severity) || a.emp_no.localeCompare(b.emp_no),
    );
  }, [review]);

  const p = review?.parameters;
  const counts = review?.summary.alerts_by_severity;
  const hasData = (review?.employees ?? []).some((e) => e.days.length > 0);

  return (
    <AppShell
      title={t('nav.review')}
      description={t('rev.desc')}
      actions={
        <Button variant="outline" size="sm" onClick={() => void load(week)} disabled={loading}>
          <RefreshCw className={`mr-1.5 h-3.5 w-3.5 ${loading ? 'animate-spin' : ''}`} />
          {t('common.refresh')}
        </Button>
      }
    >
      <div className="space-y-6">
        <Card>
          <CardContent className="flex flex-wrap items-end gap-3 pt-6">
            <div className="space-y-1.5">
              <Label htmlFor="wk" className="text-xs">
                {t('rev.weekLabel')}
              </Label>
              <div className="flex items-center gap-1">
                <Button variant="outline" size="icon" onClick={() => goTo(shiftDays(week, -7))} title={t('rev.prev')}>
                  <ChevronLeft className="h-4 w-4" />
                </Button>
                <Input
                  id="wk"
                  type="date"
                  value={week}
                  onChange={(e) => e.target.value && goTo(e.target.value)}
                  className="w-40"
                />
                <Button variant="outline" size="icon" onClick={() => goTo(shiftDays(week, 7))} title={t('rev.next')}>
                  <ChevronRight className="h-4 w-4" />
                </Button>
              </div>
            </div>
            <p className="pb-2 text-sm text-muted-foreground">
              {t('rev.weekRange', { a: fmtDate(week), b: fmtDate(shiftDays(week, 6), true) })}
            </p>
            <Button onClick={() => void load(week)} disabled={loading}>
              <Search className="mr-1.5 h-4 w-4" />
              {t('rev.run')}
            </Button>
            <Button variant="secondary" onClick={() => void seedWeek()} disabled={seeding || !!missingYear}>
              {seeding ? <Loader2 className="mr-1.5 h-4 w-4 animate-spin" /> : <Database className="mr-1.5 h-4 w-4" />}
              {t('rev.seed')}
            </Button>
          </CardContent>
        </Card>

        {loading ? (
          <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            {[0, 1, 2, 3].map((i) => (
              <Skeleton key={i} className="h-28 w-full" />
            ))}
          </div>
        ) : missingYear ? (
          <Card>
            <CardContent className="py-14 text-center">
              <Scale className="mx-auto h-10 w-10 text-muted-foreground" />
              <p className="mt-3 text-base font-semibold">{t('rev.noParamsTitle')}</p>
              <p className="mx-auto mt-1.5 max-w-md text-sm text-muted-foreground">{missingYear}</p>
              <Button className="mt-5" onClick={() => goTo(FIRST_WEEK_2027)}>
                {t('rev.goTo2027')}
              </Button>
            </CardContent>
          </Card>
        ) : review ? (
          <>
            <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
              {[
                {
                  label: t('rev.kpi.rules', { year: review.year }),
                  value: fmtMinutes(p?.max_weekly_minutes),
                  hint: t('rev.kpi.rulesHint', {
                    a: fmtMinutes(p?.double_weekly_cap_minutes),
                    b: fmtMinutes(p?.triple_weekly_cap_minutes),
                  }),
                  icon: Scale,
                },
                {
                  label: t('rev.kpi.employees'),
                  value: fmtPeople(review.summary.employees),
                  hint: t('rev.kpi.employeesHint', { n: fmtPeople(review.summary.employees_with_alerts) }),
                  icon: Info,
                },
                {
                  label: t('rev.kpi.violations'),
                  value: fmtCount(counts?.incumplimiento ?? 0),
                  hint: t('rev.kpi.violationsHint', { n: fmtPeople(review.summary.employees_with_violations) }),
                  icon: AlertOctagon,
                },
                {
                  label: t('rev.kpi.warnings'),
                  value: fmtCount(counts?.advertencia ?? 0),
                  hint: t('rev.kpi.warningsHint', { n: fmtCount(counts?.info ?? 0) }),
                  icon: AlertTriangle,
                },
              ].map((kpi) => {
                const Icon = kpi.icon;
                return (
                  <Card key={kpi.label}>
                    <CardContent className="pt-6">
                      <div className="flex items-start justify-between gap-2">
                        <p className="text-xs font-medium uppercase tracking-wider text-muted-foreground">
                          {kpi.label}
                        </p>
                        <Icon className="h-4 w-4 shrink-0 text-muted-foreground" />
                      </div>
                      <p className="num mt-2 text-2xl font-bold tracking-tight">{kpi.value}</p>
                      <p className="mt-1 text-xs text-muted-foreground">{kpi.hint}</p>
                    </CardContent>
                  </Card>
                );
              })}
            </div>

            {!hasData ? (
              <Card>
                <CardContent className="py-12 text-center">
                  <Scale className="mx-auto h-8 w-8 text-muted-foreground" />
                  <p className="mt-3 text-sm font-semibold">{t('rev.emptyTitle')}</p>
                  <p className="mx-auto mt-1 max-w-md text-xs text-muted-foreground">{t('rev.emptyDesc')}</p>
                </CardContent>
              </Card>
            ) : (
              <>
                {allAlerts.length > 0 ? (
                  <Card>
                    <CardHeader>
                      <CardTitle className="text-base">{t('rev.alertsTitle')}</CardTitle>
                      <CardDescription>{t('rev.alertsDesc')}</CardDescription>
                    </CardHeader>
                    <CardContent className="space-y-2">
                      {allAlerts.map((a, i) => (
                        <div
                          key={`${a.emp_no}-${a.code}-${a.work_date ?? ''}-${i}`}
                          className="flex items-start gap-2.5 rounded-md border border-border px-3 py-2 text-sm"
                        >
                          <SeverityIcon severity={a.severity} />
                          <div className="min-w-0 flex-1">
                            <span className="font-medium">{a.employee_name}</span>
                            <span className="text-muted-foreground"> · {a.message}</span>
                          </div>
                          <span className="shrink-0 text-xs text-muted-foreground">
                            {a.work_date ? `${a.work_date} · ` : ''}
                            {t('rev.article', { n: a.article })}
                          </span>
                        </div>
                      ))}
                    </CardContent>
                  </Card>
                ) : null}

                <Card>
                  <CardHeader>
                    <CardTitle className="text-base">{t('rev.tableTitle')}</CardTitle>
                    <CardDescription>{t('rev.tableDesc')}</CardDescription>
                  </CardHeader>
                  <CardContent className="overflow-x-auto">
                    <Table>
                      <TableHeader>
                        <TableRow>
                          <TableHead>{t('common.employee')}</TableHead>
                          <TableHead>{t('rev.th.shift')}</TableHead>
                          <TableHead className="text-right">{t('rev.th.ordinary')}</TableHead>
                          <TableHead className="text-right">{t('rev.th.double')}</TableHead>
                          <TableHead className="text-right">{t('rev.th.triple')}</TableHead>
                          <TableHead className="text-right">{t('rev.th.rest')}</TableHead>
                          <TableHead className="text-right">{t('rev.th.sundays')}</TableHead>
                          <TableHead>{t('rev.th.alerts')}</TableHead>
                          <TableHead className="w-10" />
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {review.employees.map((e) => {
                          const open = expanded.has(e.emp_no);
                          const bySeverity = SEVERITY_ORDER.map((s) => ({
                            s,
                            n: e.alerts.filter((a) => a.severity === s).length,
                          })).filter((x) => x.n > 0);
                          return (
                            <Fragment key={e.emp_no}>
                              <TableRow className="cursor-pointer" onClick={() => toggle(e.emp_no)}>
                                <TableCell>
                                  <div className="font-medium">{e.employee_name}</div>
                                  <div className="text-xs text-muted-foreground">
                                    {e.emp_no} · {e.department}
                                  </div>
                                </TableCell>
                                <TableCell className="text-sm">
                                  <div className="capitalize">{e.shift_type}</div>
                                  <div className="num text-xs text-muted-foreground">
                                    {e.schedule} · {t('rev.cap', { a: fmtMinutes(e.daily_cap_minutes) })}
                                  </div>
                                </TableCell>
                                <TableCell className="num text-right text-sm">{fmtMinutes(e.ordinary_minutes)}</TableCell>
                                <TableCell className="num text-right text-sm">
                                  {e.double_minutes > 0 ? fmtMinutes(e.double_minutes) : '—'}
                                </TableCell>
                                <TableCell className="num text-right text-sm">
                                  {e.triple_minutes > 0 ? (
                                    <span
                                      className={
                                        e.triple_minutes > (p?.triple_weekly_cap_minutes ?? Infinity)
                                          ? 'font-semibold text-destructive'
                                          : 'font-medium text-amber-700'
                                      }
                                    >
                                      {fmtMinutes(e.triple_minutes)}
                                    </span>
                                  ) : (
                                    '—'
                                  )}
                                </TableCell>
                                <TableCell className="num text-right text-sm">
                                  {e.rest_day_minutes > 0 ? fmtMinutes(e.rest_day_minutes) : '—'}
                                </TableCell>
                                <TableCell className="num text-right text-sm">{e.sundays_worked || '—'}</TableCell>
                                <TableCell>
                                  <div className="flex flex-wrap gap-1">
                                    {bySeverity.length === 0 ? (
                                      <span className="text-xs text-muted-foreground">{t('rev.noAlerts')}</span>
                                    ) : (
                                      bySeverity.map(({ s, n }) => (
                                        <Badge key={s} variant={severityVariant(s)} className="whitespace-nowrap text-[11px]">
                                          {n} {t(`${n === 1 ? 'sev1' : 'sev'}.${s}` as 'sev.info')}
                                        </Badge>
                                      ))
                                    )}
                                  </div>
                                </TableCell>
                                <TableCell>
                                  {open ? (
                                    <ChevronUp className="h-4 w-4 text-muted-foreground" />
                                  ) : (
                                    <ChevronDown className="h-4 w-4 text-muted-foreground" />
                                  )}
                                </TableCell>
                              </TableRow>
                              {open ? (
                                <TableRow className="bg-muted/40 hover:bg-muted/40">
                                  <TableCell colSpan={9} className="p-4">
                                    <div className="grid gap-4 xl:grid-cols-[3fr_2fr]">
                                      <Table>
                                        <TableHeader>
                                          <TableRow>
                                            <TableHead>{t('common.date')}</TableHead>
                                            <TableHead className="text-right">{t('rev.th.scheduled')}</TableHead>
                                            <TableHead className="text-right">{t('rev.th.worked')}</TableHead>
                                            <TableHead className="text-right">{t('rev.th.ordinary')}</TableHead>
                                            <TableHead className="text-right">{t('rev.th.double')}</TableHead>
                                            <TableHead className="text-right">{t('rev.th.triple')}</TableHead>
                                          </TableRow>
                                        </TableHeader>
                                        <TableBody>
                                          {e.days.map((d) => (
                                            <TableRow key={d.work_date}>
                                              <TableCell className="num text-xs">
                                                {WEEKDAYS[(new Date(`${d.work_date}T00:00:00`).getDay() + 6) % 7]}{' '}
                                                {d.work_date.slice(5)}
                                                {d.scheduled_minutes === 0 ? (
                                                  <Badge variant="outline" className="ml-1.5 text-[10px]">
                                                    {t('rev.restDay')}
                                                  </Badge>
                                                ) : null}
                                              </TableCell>
                                              <TableCell className="num text-right text-xs">
                                                {fmtMinutes(d.scheduled_minutes)}
                                              </TableCell>
                                              <TableCell className="num text-right text-xs">
                                                {fmtMinutes(d.worked_minutes)}
                                              </TableCell>
                                              <TableCell className="num text-right text-xs">
                                                {d.scheduled_minutes === 0 ? '—' : fmtMinutes(d.ordinary_minutes)}
                                              </TableCell>
                                              <TableCell className="num text-right text-xs">
                                                {d.double_minutes > 0 ? fmtMinutes(d.double_minutes) : '—'}
                                              </TableCell>
                                              <TableCell className="num text-right text-xs">
                                                {d.triple_minutes > 0 ? fmtMinutes(d.triple_minutes) : '—'}
                                              </TableCell>
                                            </TableRow>
                                          ))}
                                        </TableBody>
                                      </Table>
                                      <div className="space-y-2">
                                        {e.alerts.length === 0 ? (
                                          <p className="text-sm text-muted-foreground">{t('rev.noAlertsLong')}</p>
                                        ) : (
                                          e.alerts.map((a, i) => (
                                            <div
                                              key={`${a.code}-${i}`}
                                              className="flex items-start gap-2 rounded-md border border-border bg-background px-3 py-2 text-xs"
                                            >
                                              <SeverityIcon severity={a.severity} />
                                              <div className="min-w-0 flex-1">
                                                <div className="font-medium">{a.message}</div>
                                                <div className="mt-0.5 text-muted-foreground">
                                                  {a.code} · {t('rev.article', { n: a.article })}
                                                  {a.work_date ? ` · ${a.work_date}` : ''}
                                                </div>
                                              </div>
                                            </div>
                                          ))
                                        )}
                                      </div>
                                    </div>
                                  </TableCell>
                                </TableRow>
                              ) : null}
                            </Fragment>
                          );
                        })}
                      </TableBody>
                    </Table>
                    <p className="mt-4 text-xs text-muted-foreground">{t('rev.footer')}</p>
                  </CardContent>
                </Card>
              </>
            )}
          </>
        ) : null}
      </div>
    </AppShell>
  );
}
