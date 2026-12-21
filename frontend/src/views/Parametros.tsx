'use client';

import { useCallback, useEffect, useState } from 'react';
import { RefreshCw, Scale } from 'lucide-react';
import { toast } from 'sonner';
import AppShell from '@/components/AppShell';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Skeleton } from '@/components/ui/skeleton';
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table';
import { LegalParameters, apiError, callApi } from '@/lib/api';
import { useI18n } from '@/lib/i18n';

export default function Parametros() {
  const { t, fmtMinutes } = useI18n();
  const [rows, setRows] = useState<LegalParameters[]>([]);
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      setRows(await callApi<LegalParameters[]>('/api/v1/legal/parameters', 'GET'));
    } catch (e) {
      toast.error(apiError(e, t('par.loadFail')));
    } finally {
      setLoading(false);
    }
  }, [t]);

  useEffect(() => {
    void load();
  }, [load]);

  const first = rows[0];

  return (
    <AppShell
      title={t('nav.params')}
      description={t('par.desc')}
      actions={
        <Button variant="outline" size="sm" onClick={() => void load()} disabled={loading}>
          <RefreshCw className={`mr-1.5 h-3.5 w-3.5 ${loading ? 'animate-spin' : ''}`} />
          {t('common.refresh')}
        </Button>
      }
    >
      <div className="space-y-6">
        <Card>
          <CardHeader>
            <CardTitle className="text-base">{t('par.byYearTitle')}</CardTitle>
            <CardDescription>{t('par.byYearDesc')}</CardDescription>
          </CardHeader>
          <CardContent className="overflow-x-auto">
            {loading ? (
              <div className="space-y-2">
                {[0, 1, 2, 3].map((i) => (
                  <Skeleton key={i} className="h-10 w-full" />
                ))}
              </div>
            ) : (
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>{t('par.th.year')}</TableHead>
                    <TableHead className="text-right">{t('par.th.weekly')}</TableHead>
                    <TableHead className="text-right">{t('par.th.doubles')}</TableHead>
                    <TableHead className="text-right">{t('par.th.triples')}</TableHead>
                    <TableHead className="text-right">{t('par.th.dailyMax')}</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {rows.map((r) => (
                    <TableRow key={r.year}>
                      <TableCell className="num font-medium">{r.year}</TableCell>
                      <TableCell className="num text-right">{fmtMinutes(r.max_weekly_minutes)}</TableCell>
                      <TableCell className="num text-right">{fmtMinutes(r.double_weekly_cap_minutes)}</TableCell>
                      <TableCell className="num text-right">{fmtMinutes(r.triple_weekly_cap_minutes)}</TableCell>
                      <TableCell className="num text-right">{fmtMinutes(r.max_daily_total_minutes)}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            )}
          </CardContent>
        </Card>

        {first ? (
          <div className="grid gap-6 lg:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle className="text-base">{t('par.shiftsTitle')}</CardTitle>
                <CardDescription>{t('par.shiftsDesc', { a: first.night_start, b: first.night_end })}</CardDescription>
              </CardHeader>
              <CardContent>
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>{t('par.th.shift')}</TableHead>
                      <TableHead>{t('par.th.when')}</TableHead>
                      <TableHead className="text-right">{t('par.th.cap')}</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    <TableRow>
                      <TableCell className="font-medium">{t('par.shift.day')}</TableCell>
                      <TableCell className="text-sm text-muted-foreground">
                        {t('par.shift.dayWhen', { a: first.night_end, b: first.night_start })}
                      </TableCell>
                      <TableCell className="num text-right">{fmtMinutes(first.daily_cap_day_minutes)}</TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell className="font-medium">{t('par.shift.night')}</TableCell>
                      <TableCell className="text-sm text-muted-foreground">
                        {t('par.shift.nightWhen', { a: first.night_start, b: first.night_end })}
                      </TableCell>
                      <TableCell className="num text-right">{fmtMinutes(first.daily_cap_night_minutes)}</TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell className="font-medium">{t('par.shift.mixed')}</TableCell>
                      <TableCell className="text-sm text-muted-foreground">
                        {t('par.shift.mixedWhen', { a: fmtMinutes(first.mixed_night_max_minutes) })}
                      </TableCell>
                      <TableCell className="num text-right">{fmtMinutes(first.daily_cap_mixed_minutes)}</TableCell>
                    </TableRow>
                  </TableBody>
                </Table>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="text-base">{t('par.rulesTitle')}</CardTitle>
                <CardDescription>{t('par.rulesDesc')}</CardDescription>
              </CardHeader>
              <CardContent className="space-y-3 text-sm">
                <ol className="list-decimal space-y-2 pl-5">
                  <li>{t('par.rule1')}</li>
                  <li>{t('par.rule2')}</li>
                  <li>
                    {t('par.rule3', {
                      a: fmtMinutes(first.double_daily_cap_minutes),
                      n: first.double_max_days,
                    })}
                  </li>
                  <li>{t('par.rule4', { a: fmtMinutes(first.triple_weekly_cap_minutes) })}</li>
                  <li>{t('par.rule5')}</li>
                </ol>
                <div className="flex items-start gap-2 rounded-md border border-border bg-muted/40 p-3 text-xs text-muted-foreground">
                  <Scale className="mt-0.5 h-3.5 w-3.5 shrink-0" />
                  <span>{t('par.note', { src: first.source ?? '' })}</span>
                </div>
              </CardContent>
            </Card>
          </div>
        ) : null}
      </div>
    </AppShell>
  );
}
