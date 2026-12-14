/** Preliminary costs only: assumes ordinary online external business payments. */
export function estimateFees(payments: number, receipts: number) {
  if (!Number.isSafeInteger(payments) || payments < 0 || payments > 10000 || !Number.isSafeInteger(receipts) || receipts < 0 || receipts > 10_000_000_000) throw new RangeError('Invalid input');
  return [
    {key:'tbank', name:'Т-Банк', tariff:'Простой', maintenance:490, payments:payments*49, source:'https://www.tbank.ru/business/rko/', note:'Базовая плата; 0 ₽ за обслуживание при условиях банка не учтены. Переводы внутри банка не входят в расчёт.'},
    {key:'alfa', name:'Альфа-Банк', tariff:'Ноль за обслуживание', maintenance:receipts>1_000_000?990:0, payments:Math.max(0,payments-3)*149, source:'https://alfabank.ru/sme/tariffs/', note:'0 ₽ при поступлениях до 1 млн ₽ в месяц, иначе 990 ₽; 3 платежа включены. Условия и исключения уточняйте в банке.'},
    {key:'ozon', name:'Ozon Банк', tariff:'Начальный', maintenance:0, payments:Math.max(0,payments-5)*49, source:'https://finance.ozon.ru/business/rko/ip/tarify', note:'5 внешних платежей включены; тарифы ИП и ООО и иные комиссии различаются.'},
  ];
}
