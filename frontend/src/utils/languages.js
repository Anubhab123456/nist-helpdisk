export const LANGUAGES = [
  { code: 'auto',  name: 'Auto Detect', flag: '🌐' },
  { code: 'en',    name: 'English',     flag: '🇬🇧' },
  { code: 'hi',    name: 'हिन्दी',       flag: '🇮🇳' },
  { code: 'kn',    name: 'ಕನ್ನಡ',        flag: '🇮🇳' },
  { code: 'te',    name: 'తెలుగు',       flag: '🇮🇳' },
  { code: 'ta',    name: 'தமிழ்',        flag: '🇮🇳' },
  { code: 'ml',    name: 'മലയാളം',       flag: '🇮🇳' },
  { code: 'bn',    name: 'বাংলা',        flag: '🇮🇳' },
  { code: 'mr',    name: 'मराठी',        flag: '🇮🇳' },
  { code: 'or',    name: 'ଓଡ଼ିଆ',        flag: '🇮🇳' },
  { code: 'gu',    name: 'ગુજરાતી',      flag: '🇮🇳' },
  { code: 'pa',    name: 'ਪੰਜਾਬੀ',       flag: '🇮🇳' },
]

export const LANG_NAMES = Object.fromEntries(
  LANGUAGES.map(l => [l.code, l.name])
)

export const LANG_TO_BCP47 = {
  en: 'en-US', hi: 'hi-IN', kn: 'kn-IN', te: 'te-IN',
  ta: 'ta-IN', ml: 'ml-IN', bn: 'bn-IN', mr: 'mr-IN',
  or: 'or-IN', gu: 'gu-IN', pa: 'pa-IN',
}
