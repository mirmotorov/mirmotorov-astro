// src/utils/accessories-taxonomy.ts
// Классификация и структура каталога аксессуаров, экипировки, масел и расходников
import rawData from '../data/catalog/parts_and_accessories.json';

export interface AccessorySubcategory {
  slug: string;
  title: string;
  description?: string;
}

export interface AccessoryCategory {
  slug: string;
  title: string;
  description: string;
  subcategories: AccessorySubcategory[];
}

export const ACCESSORY_CATEGORIES: AccessoryCategory[] = [
  {
    slug: 'kvadrocikly',
    title: 'Квадроциклы',
    description: 'Кофры, канистры, защита днища, оптика, вынос радиатора, расширители арок, стекла и оснащение для квадроциклов.',
    subcategories: [
      { slug: 'kofry', title: 'Кофры для квадроциклов' },
      { slug: 'kanistry', title: 'Канистры и баки' },
      { slug: 'zashchita', title: 'Защита днища и рычагов' },
      { slug: 'fary', title: 'Фары и дополнительный свет' },
      { slug: 'shnorkeli-i-vynos', title: 'Вынос радиатора и шноркели' },
      { slug: 'rasshiriteli-arok', title: 'Расширители арок' },
      { slug: 'otvaly', title: 'Снегоуборочные отвалы' },
      { slug: 'podogrev', title: 'Подогрев ручек и курка' },
      { slug: 'stekla', title: 'Ветровые стекла для ATV' },
      { slug: 'chehly', title: 'Защитные чехлы для ATV' },
      { slug: 'krepezh', title: 'Крепеж и площадки' },
      { slug: 'dop-oborudovanie', title: 'Дополнительное оборудование' }
    ]
  },
  {
    slug: 'snegohody',
    title: 'Снегоходы',
    description: 'Ветровые стекла, стояночные чехлы, сани-волокуши, накладки на лыжи, кофры, гусеницы и подогрев ДВС для снегоходов.',
    subcategories: [
      { slug: 'stekla', title: 'Ветровые стекла' },
      { slug: 'chehly', title: 'Защитные чехлы' },
      { slug: 'sani-volokushi', title: 'Сани-волокуши' },
      { slug: 'lyzhi-i-rasshiriteli', title: 'Лыжи и расширители' },
      { slug: 'kofry', title: 'Кофры и сумки для снегоходов' },
      { slug: 'gusenicy', title: 'Гусеницы для снегоходов' },
      { slug: 'podogrev-dvs', title: 'Подогрев ДВС' },
      { slug: 'zashchita', title: 'Защита снегоходов' },
      { slug: 'dop-oborudovanie', title: 'Дополнительное оборудование' }
    ]
  },
  {
    slug: 'lodki-i-motory',
    title: 'Лодки и моторы',
    description: 'Гребные винты, дистанционное управление, сиденья, топливные системы, помпы, электрооборудование и чехлы для лодок и моторов.',
    subcategories: [
      { slug: 'vinty', title: 'Гребные винты' },
      { slug: 'distancionnoe-upravlenie', title: 'Рулевое и дистанционное управление' },
      { slug: 'sidenya-i-stojki', title: 'Сиденья и стойки' },
      { slug: 'toplivnaya-sistema', title: 'Топливная система и баки' },
      { slug: 'elektrika-i-svet', title: 'Электрооборудование и свет' },
      { slug: 'nasosy-i-pompy', title: 'Помпы и насосы' },
      { slug: 'trancy-i-yakornoe', title: 'Транцы и якорное оборудование' },
      { slug: 'chehly-i-sumki', title: 'Чехлы, сумки и ящики' },
      { slug: 'krepezh', title: 'Крепеж и фурнитура' },
      { slug: 'dop-oborudovanie', title: 'Дополнительное оснащение' }
    ]
  },
  {
    slug: 'rashodniki',
    title: 'Расходники',
    description: 'Оригинальные моторные и трансмиссионные масла Motul и Yamalube, свечи зажигания NGK, аккумуляторы, ремни вариатора и смазки.',
    subcategories: [
      { slug: 'masla-motul', title: 'Масла и химия Motul' },
      { slug: 'masla-yamalube', title: 'Оригинальные масла Yamalube' },
      { slug: 'masla-i-himiya', title: 'Масла и тех. жидкости' },
      { slug: 'svechi', title: 'Свечи зажигания' },
      { slug: 'akkumulyatory', title: 'Аккумуляторы' },
      { slug: 'remni-variatora', title: 'Ремни вариатора' },
      { slug: 'obshchee', title: 'Прочие расходные материалы' }
    ]
  },
  {
    slug: 'ekipirovka',
    title: 'Экипировка',
    description: 'Шлемы, маски и очки, куртки, штаны, дождевики, защита тела, перчатки, спасательные жилеты и обувь FXR, Dragonfly, IXS.',
    subcategories: [
      { slug: 'shlemy', title: 'Шлемы и подшлемники' },
      { slug: 'ochki-i-maski', title: 'Очки и маски' },
      { slug: 'odezhda', title: 'Куртки, брюки и костюмы' },
      { slug: 'zashchita-i-perchatki', title: 'Защита тела и перчатки' },
      { slug: 'zhilety', title: 'Спасательные жилеты' },
      { slug: 'aksessuary-i-obuv', title: 'Обувь, сумки и аксессуары' },
      { slug: 'obshchee', title: 'Прочая экипировка' }
    ]
  },
  {
    slug: 'pricepy',
    title: 'Прицепы',
    description: 'Запчасти, сцепные устройства, фонари, замковые механизмы и аксессуары для легковых и лодочных прицепов.',
    subcategories: [
      { slug: 'zapchasti-pricepov', title: 'Запчасти и аксессуары для прицепов' }
    ]
  },
  {
    slug: 'shiny-i-diski',
    title: 'Шины и диски',
    description: 'Шины для квадроциклов и мототехники, колесные диски, грязевая резина и сопутствующие товары.',
    subcategories: [
      { slug: 'shiny', title: 'Шины для мототехники' },
      { slug: 'diski', title: 'Колесные диски' }
    ]
  },
  {
    slug: 'lebedki',
    title: 'Лебедки',
    description: 'Электрические лебедки для квадроциклов и снегоходов, синтетические и стальные тросы, клюзы, пульты управления.',
    subcategories: [
      { slug: 'lebedki-atv', title: 'Электрические лебедки' },
      { slug: 'trosy-i-aksessuary', title: 'Тросы, клюзы и аксессуары' }
    ]
  }
];

export interface ClassifiedAccessoryItem {
  code: string;
  slug: string;
  article: string;
  title: string;
  categorySlug: string;
  categoryTitle: string;
  subSlug: string;
  subTitle: string;
  categoryRaw: string;
  quantity: number;
  price: number | null;
  unit: string;
  photos: string[];
  scheme_number?: string | null;
  description?: string;
  brand?: string | null;
}

export function classifyAccessoryItem(item: any): { catSlug: string; catTitle: string; subSlug: string; subTitle: string } {
  const c = (item.category || '').toLowerCase();
  const t = (item.title || '').toLowerCase();
  const s = (item.section || '').toLowerCase();
  const full = `${c} ${t} ${s}`;

  // 1. Лебедки
  if (c.startsWith('лебедки') || (full.includes('лебедк') && !full.includes('прицеп'))) {
    if (full.includes('трос') || full.includes('клюз') || full.includes('пульт') || full.includes('крюк')) {
      return { catSlug: 'lebedki', catTitle: 'Лебедки', subSlug: 'trosy-i-aksessuary', subTitle: 'Тросы, клюзы и аксессуары' };
    }
    return { catSlug: 'lebedki', catTitle: 'Лебедки', subSlug: 'lebedki-atv', subTitle: 'Электрические лебедки' };
  }

  // 2. Шины и диски
  if (c.startsWith('шины') || c.startsWith('диски') || full.includes('покрышк') || (full.includes('шин') && !full.includes('машин')) || full.includes('диск кол')) {
    if (c.startsWith('диски') || full.includes('диск')) {
      return { catSlug: 'shiny-i-diski', catTitle: 'Шины и диски', subSlug: 'diski', subTitle: 'Колесные диски' };
    }
    return { catSlug: 'shiny-i-diski', catTitle: 'Шины и диски', subSlug: 'shiny', subTitle: 'Шины для мототехники' };
  }

  // 3. Прицепы
  if (c.startsWith('прицепы') || full.includes('прицеп')) {
    return { catSlug: 'pricepy', catTitle: 'Прицепы', subSlug: 'zapchasti-pricepov', subTitle: 'Запчасти и аксессуары для прицепов' };
  }

  // 4. Экипировка
  if (
    c.startsWith('экипировка') ||
    c.startsWith('спасательные жилеты') ||
    full.includes('шлем') ||
    full.includes('подшлемник') ||
    full.includes('очки') ||
    full.includes('маска') ||
    full.includes('перчатки') ||
    full.includes('куртк') ||
    full.includes('брюк') ||
    full.includes('штаны') ||
    full.includes('джерси') ||
    full.includes('дождевик') ||
    full.includes('ботинк') ||
    full.includes('жилет')
  ) {
    if (c.startsWith('спасательные жилеты') || full.includes('жилет')) {
      return { catSlug: 'ekipirovka', catTitle: 'Экипировка', subSlug: 'zhilety', subTitle: 'Спасательные жилеты' };
    }
    if (full.includes('шлем') || full.includes('подшлемник')) {
      return { catSlug: 'ekipirovka', catTitle: 'Экипировка', subSlug: 'shlemy', subTitle: 'Шлемы и подшлемники' };
    }
    if (full.includes('очк') || full.includes('маск')) {
      return { catSlug: 'ekipirovka', catTitle: 'Экипировка', subSlug: 'ochki-i-maski', subTitle: 'Очки и маски' };
    }
    if (full.includes('куртк') || full.includes('брюк') || full.includes('штаны') || full.includes('джерси') || full.includes('дождевик') || full.includes('джинс') || full.includes('футболк')) {
      return { catSlug: 'ekipirovka', catTitle: 'Экипировка', subSlug: 'odezhda', subTitle: 'Куртки, брюки и костюмы' };
    }
    if (full.includes('защит') || full.includes('перчатк')) {
      return { catSlug: 'ekipirovka', catTitle: 'Экипировка', subSlug: 'zashchita-i-perchatki', subTitle: 'Защита тела и перчатки' };
    }
    if (full.includes('gopro') || full.includes('рюкзак') || full.includes('сумк') || full.includes('sidi') || full.includes('ботинк')) {
      return { catSlug: 'ekipirovka', catTitle: 'Экипировка', subSlug: 'aksessuary-i-obuv', subTitle: 'Обувь, сумки и аксессуары' };
    }
    return { catSlug: 'ekipirovka', catTitle: 'Экипировка', subSlug: 'obshchee', subTitle: 'Прочая экипировка' };
  }

  // 5. Расходники (масла, свечи, аккумуляторы, ремни)
  if (
    c.startsWith('масла') ||
    c.startsWith('свечи') ||
    c.startsWith('аккумуляторы') ||
    c.startsWith('ремни вариатора') ||
    full.includes('свеч') ||
    full.includes('аккумул') ||
    full.includes('ремень вариатор') ||
    full.includes('ремни вариатор') ||
    full.includes('motul') ||
    full.includes('yamalube') ||
    full.includes('масло') ||
    full.includes('жидкост') ||
    full.includes('смазк') ||
    full.includes('антифриз')
  ) {
    if (c.startsWith('масла') || full.includes('масло') || full.includes('motul') || full.includes('yamalube') || full.includes('жидкост') || full.includes('смазк') || full.includes('антифриз')) {
      if (full.includes('motul')) return { catSlug: 'rashodniki', catTitle: 'Расходники', subSlug: 'masla-motul', subTitle: 'Масла и химия Motul' };
      if (full.includes('yamalube')) return { catSlug: 'rashodniki', catTitle: 'Расходники', subSlug: 'masla-yamalube', subTitle: 'Оригинальные масла Yamalube' };
      return { catSlug: 'rashodniki', catTitle: 'Расходники', subSlug: 'masla-i-himiya', subTitle: 'Масла и тех. жидкости' };
    }
    if (c.startsWith('свечи') || full.includes('свеч')) return { catSlug: 'rashodniki', catTitle: 'Расходники', subSlug: 'svechi', subTitle: 'Свечи зажигания' };
    if (c.startsWith('аккумуляторы') || full.includes('аккумул')) return { catSlug: 'rashodniki', catTitle: 'Расходники', subSlug: 'akkumulyatory', subTitle: 'Аккумуляторы' };
    if (c.startsWith('ремни вариатора') || full.includes('ремен')) return { catSlug: 'rashodniki', catTitle: 'Расходники', subSlug: 'remni-variatora', subTitle: 'Ремни вариатора' };
    return { catSlug: 'rashodniki', catTitle: 'Расходники', subSlug: 'obshchee', subTitle: 'Прочие расходные материалы' };
  }

  // 6. Квадроциклы
  if (c.startsWith('квадроциклы') || c.startsWith('мотоциклы') || full.includes('квадроцикл') || full.includes('atv')) {
    if (full.includes('кофр')) return { catSlug: 'kvadrocikly', catTitle: 'Квадроциклы', subSlug: 'kofry', subTitle: 'Кофры для квадроциклов' };
    if (full.includes('канистр') || full.includes('бак')) return { catSlug: 'kvadrocikly', catTitle: 'Квадроциклы', subSlug: 'kanistry', subTitle: 'Канистры и баки' };
    if (full.includes('защит')) return { catSlug: 'kvadrocikly', catTitle: 'Квадроциклы', subSlug: 'zashchita', subTitle: 'Защита днища и рычагов' };
    if (full.includes('фар') || full.includes('свет') || full.includes('ламп')) return { catSlug: 'kvadrocikly', catTitle: 'Квадроциклы', subSlug: 'fary', subTitle: 'Фары и дополнительный свет' };
    if (full.includes('вынос радиатора') || full.includes('шноркел')) return { catSlug: 'kvadrocikly', catTitle: 'Квадроциклы', subSlug: 'shnorkeli-i-vynos', subTitle: 'Вынос радиатора и шноркели' };
    if (full.includes('расширител')) return { catSlug: 'kvadrocikly', catTitle: 'Квадроциклы', subSlug: 'rasshiriteli-arok', subTitle: 'Расширители арок' };
    if (full.includes('отвал')) return { catSlug: 'kvadrocikly', catTitle: 'Квадроциклы', subSlug: 'otvaly', subTitle: 'Снегоуборочные отвалы' };
    if (full.includes('подогрев')) return { catSlug: 'kvadrocikly', catTitle: 'Квадроциклы', subSlug: 'podogrev', subTitle: 'Подогрев ручек и курка' };
    if (full.includes('стекл')) return { catSlug: 'kvadrocikly', catTitle: 'Квадроциклы', subSlug: 'stekla', subTitle: 'Ветровые стекла для ATV' };
    if (full.includes('чехол') || full.includes('чехлы')) return { catSlug: 'kvadrocikly', catTitle: 'Квадроциклы', subSlug: 'chehly', subTitle: 'Защитные чехлы для ATV' };
    if (full.includes('крепеж') || full.includes('креплен') || full.includes('площадк')) return { catSlug: 'kvadrocikly', catTitle: 'Квадроциклы', subSlug: 'krepezh', subTitle: 'Крепеж и площадки' };
    return { catSlug: 'kvadrocikly', catTitle: 'Квадроциклы', subSlug: 'dop-oborudovanie', subTitle: 'Дополнительное оборудование' };
  }

  // 7. Снегоходы
  if (c.startsWith('снегоходы') || c.startsWith('гусеницы') || full.includes('снегоход') || full.includes('сани') || full.includes('гусениц')) {
    if (full.includes('стекл')) return { catSlug: 'snegohody', catTitle: 'Снегоходы', subSlug: 'stekla', subTitle: 'Ветровые стекла' };
    if (full.includes('чехол') || full.includes('чехлы')) return { catSlug: 'snegohody', catTitle: 'Снегоходы', subSlug: 'chehly', subTitle: 'Защитные чехлы' };
    if (full.includes('сани') || full.includes('волокуш')) return { catSlug: 'snegohody', catTitle: 'Снегоходы', subSlug: 'sani-volokushi', subTitle: 'Сани-волокуши' };
    if (full.includes('лыж') || full.includes('расширител') || full.includes('накладк')) return { catSlug: 'snegohody', catTitle: 'Снегоходы', subSlug: 'lyzhi-i-rasshiriteli', subTitle: 'Лыжи и расширители' };
    if (full.includes('кофр')) return { catSlug: 'snegohody', catTitle: 'Снегоходы', subSlug: 'kofry', subTitle: 'Кофры и сумки для снегоходов' };
    if (full.includes('подогрев')) return { catSlug: 'snegohody', catTitle: 'Снегоходы', subSlug: 'podogrev-dvs', subTitle: 'Подогрев ДВС' };
    if (c.startsWith('гусеницы') || full.includes('гусениц')) return { catSlug: 'snegohody', catTitle: 'Снегоходы', subSlug: 'gusenicy', subTitle: 'Гусеницы для снегоходов' };
    if (full.includes('защит')) return { catSlug: 'snegohody', catTitle: 'Снегоходы', subSlug: 'zashchita', subTitle: 'Защита снегоходов' };
    return { catSlug: 'snegohody', catTitle: 'Снегоходы', subSlug: 'dop-oborudovanie', subTitle: 'Дополнительное оборудование' };
  }

  // 8. Лодки и моторы
  if (c.startsWith('лодки и моторы') || full.includes('лодк') || full.includes('винт') || full.includes('рулев') || full.includes('газ-реверс') || full.includes('транец') || full.includes('помпа') || full.includes('насос')) {
    if (full.includes('винт')) return { catSlug: 'lodki-i-motory', catTitle: 'Лодки и моторы', subSlug: 'vinty', subTitle: 'Гребные винты' };
    if (full.includes('рулев') || full.includes('газ-реверс') || full.includes('трос') || full.includes('машинк') || full.includes('тяг') || full.includes('колес')) return { catSlug: 'lodki-i-motory', catTitle: 'Лодки и моторы', subSlug: 'distancionnoe-upravlenie', subTitle: 'Рулевое и дистанционное управление' };
    if (full.includes('сиден') || full.includes('кресл') || full.includes('стойк')) return { catSlug: 'lodki-i-motory', catTitle: 'Лодки и моторы', subSlug: 'sidenya-i-stojki', subTitle: 'Сиденья и стойки' };
    if (full.includes('топлив') || full.includes('бак') || full.includes('шланг') || full.includes('груш') || full.includes('коннектор')) return { catSlug: 'lodki-i-motory', catTitle: 'Лодки и моторы', subSlug: 'toplivnaya-sistema', subTitle: 'Топливная система и баки' };
    if (full.includes('электр') || full.includes('тахометр') || full.includes('прибор') || full.includes('свет') || full.includes('фонар') || full.includes('огн')) return { catSlug: 'lodki-i-motory', catTitle: 'Лодки и моторы', subSlug: 'elektrika-i-svet', subTitle: 'Электрооборудование и свет' };
    if (full.includes('насос') || full.includes('помп')) return { catSlug: 'lodki-i-motory', catTitle: 'Лодки и моторы', subSlug: 'nasosy-i-pompy', subTitle: 'Помпы и насосы' };
    if (full.includes('транец') || full.includes('якор') || full.includes('фал')) return { catSlug: 'lodki-i-motory', catTitle: 'Лодки и моторы', subSlug: 'trancy-i-yakornoe', subTitle: 'Транцы и якорное оборудование' };
    if (full.includes('кофр') || full.includes('сумк') || full.includes('чехол') || full.includes('ящик')) return { catSlug: 'lodki-i-motory', catTitle: 'Лодки и моторы', subSlug: 'chehly-i-sumki', subTitle: 'Чехлы, сумки и ящики' };
    if (full.includes('крепеж')) return { catSlug: 'lodki-i-motory', catTitle: 'Лодки и моторы', subSlug: 'krepezh', subTitle: 'Крепеж и фурнитура' };
    return { catSlug: 'lodki-i-motory', catTitle: 'Лодки и моторы', subSlug: 'dop-oborudovanie', subTitle: 'Дополнительное оснащение' };
  }

  return { catSlug: 'rashodniki', catTitle: 'Расходники', subSlug: 'obshchee', subTitle: 'Прочие расходные материалы' };
}

export function getAllAccessoryItems(): ClassifiedAccessoryItem[] {
  const nonParts = (rawData as any[]).filter(item => item.section !== 'Запчасти' && item.code);
  return nonParts.map(item => {
    const cls = classifyAccessoryItem(item);
    return {
      code: item.code,
      slug: item.slug || item.code,
      article: item.article || '',
      title: item.title,
      categorySlug: cls.catSlug,
      categoryTitle: cls.catTitle,
      subSlug: cls.subSlug,
      subTitle: cls.subTitle,
      categoryRaw: item.category || '',
      quantity: item.quantity || 0,
      price: item.price !== null ? item.price : null,
      unit: item.unit || 'шт',
      photos: Array.isArray(item.photos) ? item.photos : [],
      scheme_number: item.scheme_number || null,
      description: item.description || '',
      brand: item.brand || null
    };
  });
}
