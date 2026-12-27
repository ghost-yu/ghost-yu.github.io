import { z, type ZodType } from 'astro/zod';

export type Lang = 'tr' | 'en';
export const LANGS: readonly Lang[] = ['tr', 'en'];

export const localized = z.object({
  tr: z.string().trim().min(1),
  en: z.string().trim().min(1),
});
export type Localized = z.infer<typeof localized>;

const DATE = /^\d{4}(-\d{2})?(\/\d{4}(-\d{2})?)?$/;

/** `img` is Astro's `image()` in content.config.ts and `z.string()` in tests. */
export function makeCassetteSchema<I extends ZodType>(img: I) {
  const alted = z.object({ image: img, alt: localized });
  return z
    .object({
      order: z.number().int(),
      title: z.string().min(1),
      shortTitle: z.string().trim().min(1).optional(),
      summary: localized,
      description: localized,
      tech: z.array(z.string().min(1)).min(1),
      role: localized,
      date: z.string().regex(DATE, 'date must be YYYY, YYYY-MM or a range A/B'),
      status: z.enum(['done', 'in-progress']),
      links: z
        .object({
          github: z.url().optional(),
          demo: z.url().optional(),
          download: z.url().optional(),
        })
        .optional(),
      color: z.string().regex(/^#[0-9a-f]{6}$/i, 'color must be #rrggbb'),
      highlight: localized.optional(),
      noResults: z.boolean().optional(),
      /** kept in the crate under the radio instead of on the rug */
      boxed: z.boolean().optional(),
      media: z
        .object({
          gallery: z.array(alted).min(1).optional(),
          video: z.object({ src: z.string().min(1), poster: img.optional() }).optional(),
          diagram: alted.optional(),
          learned: localized.optional(),
        })
        .optional(),
    })
    .superRefine((c, ctx) => {
      if (!c.noResults) return;
      for (const key of ['gallery', 'video', 'diagram'] as const) {
        if (c.media?.[key]) {
          ctx.addIssue({
            code: 'custom',
            path: ['media', key],
            message: `noResults cassettes must not show ${key} (unpublished thesis results)`,
          });
        }
      }
    });
}

export function makeProfileSchema<I extends ZodType>(img: I) {
  return z.object({
    name: z.string().min(1),
    headline: z.string().trim().min(1).optional(),
    about: localized,
    contacts: z.object({
      email: z.email().optional(),
      github: z.url().optional(),
      linkedin: z.url().optional(),
    }).optional(),
    /** Optional upstream profile fields. The board links directly to the academic CV. */
    cv: z
      .object({
        academic: z.object({ tr: z.string().optional(), en: z.string().optional() }).strict().optional(),
        general: z.object({ tr: z.string().optional(), en: z.string().optional() }).strict().optional(),
      })
      .strict()
      .optional(),
    /** the "to do" note on the corkboard; only plans the owner has stated */
    plans: z.array(localized.extend({ done: z.boolean().optional() })).max(6).optional(),
    photo: img.optional(),
  });
}

/** One certificate in the top dresser drawer. The PDF itself is never published, only `image`. */
export function makeCertificateSchema<I extends ZodType>(img: I) {
  return z.object({
    order: z.number().int(),
    title: localized,
    issuer: localized,
    kind: localized,
    date: z.string().regex(/^\d{4}-\d{2}-\d{2}$/, 'date must be YYYY-MM-DD'),
    image: img,
  });
}

const points = z.array(z.string().trim().min(1)).min(1).max(5);

/** One period (internship / role) in the bottom-drawer logbook. Text comes from the CV. */
export function makeLogbookSchema<I extends ZodType>(img: I) {
  return z
    .object({
      order: z.number().int(),
      org: localized,
      /** short label for the logbook tab */
      short: localized,
      role: localized,
      place: localized,
      date: z.string().regex(DATE, 'date must be YYYY, YYYY-MM or a range A/B'),
      /** still going on (the date is the start month) */
      ongoing: z.boolean().optional(),
      points: z.object({ tr: points, en: points }),
      photos: z.array(z.object({ image: img, alt: localized })).max(4).optional(),
      tapes: z.array(z.string().min(1)).optional(),
    })
    .refine((p) => p.points.tr.length === p.points.en.length, {
      message: 'points.tr and points.en must have the same length',
      path: ['points'],
    });
}
