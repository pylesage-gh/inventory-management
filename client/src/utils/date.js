import { useI18n } from '../composables/useI18n'

const DATE_ONLY = /^(\d{4})-(\d{2})-(\d{2})$/

/**
 * Locale-aware date formatting using the app's current locale.
 * Date-only strings (YYYY-MM-DD) are treated as UTC so they never shift a day.
 * Empty values give '-'; unparseable values are returned as-is (never "Invalid Date").
 */
export function formatDate(value, options = { year: 'numeric', month: 'short', day: 'numeric' }) {
  if (value === null || value === undefined || value === '') return '-'
  const { currentLocale } = useI18n()
  const locale = currentLocale.value === 'ja' ? 'ja-JP' : 'en-US'

  const m = DATE_ONLY.exec(String(value))
  const date = m
    ? new Date(Date.UTC(Number(m[1]), Number(m[2]) - 1, Number(m[3])))
    : new Date(value)
  if (isNaN(date.getTime())) return String(value)

  return new Intl.DateTimeFormat(locale, m ? { ...options, timeZone: 'UTC' } : options).format(date)
}
