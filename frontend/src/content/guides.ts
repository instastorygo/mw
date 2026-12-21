export interface GuideSection {
  heading: string
  paragraphs: string[]
  bullets?: string[]
}

export interface Guide {
  slug: string
  title: string
  description: string
  audience: string
  readTime: string
  sections: GuideSection[]
}

export const guides: Guide[] = [
  {
    slug: 'compare-supplier-quotes',
    title: 'How to compare supplier quotes fairly',
    description: 'A practical method for comparing product specifications, tax, freight, lead times and payment terms before choosing a supplier.',
    audience: 'For buyers',
    readTime: '6 min read',
    sections: [
      {
        heading: 'Start with one clear specification',
        paragraphs: [
          'A low quote is only useful when it describes the same item you asked every supplier to price. Write down the product name, material or grade, size, finish, packaging, acceptable alternatives and intended use before you contact sellers.',
          'State the quantity and delivery destination. If you need samples, a particular certification or a delivery deadline, put that in the request rather than relying on a later phone call.',
        ],
        bullets: [
          'Use a consistent unit such as pieces, kilograms, metres or cartons.',
          'Separate required specifications from preferences.',
          'Ask each supplier to identify any substitutions clearly.',
        ],
      },
      {
        heading: 'Compare the complete commercial terms',
        paragraphs: [
          'Create a side-by-side comparison with the same fields for each response. Record unit price and price breaks, minimum order quantity, applicable tax, freight, packing charges, dispatch estimate, payment terms and how long the quote remains valid.',
          'Compare the estimated landed amount for your actual order quantity, not just the first unit price shown. A lower unit price can be offset by a higher minimum quantity, freight or a longer lead time.',
        ],
        bullets: [
          'Confirm whether prices include or exclude GST and transport.',
          'Check whether the quote is for stock on hand, made-to-order or a future production run.',
          'Record sample, warranty, return and replacement terms separately.',
        ],
      },
      {
        heading: 'Ask follow-up questions before committing',
        paragraphs: [
          'A structured enquiry makes it easier to send the same requirements to several businesses and compare their replies. MinuteWay groups a multi-seller enquiry into separate seller-specific requests; each business receives its own items and message.',
          'Before you accept a quotation, ask about anything that could change the delivered cost or schedule. Request a revised written quote when quantities, specifications or delivery terms change.',
        ],
      },
      {
        heading: 'Check the business and the transaction details',
        paragraphs: [
          'A verification badge is an identity signal, not a guarantee of product quality, payment, delivery or a dispute outcome. Review the public business profile, contact details, catalogue and the terms in the actual quotation.',
          'MinuteWay does not collect payment for marketplace enquiries. Confirm the final invoice, taxes, delivery, payment destination and return terms directly with the seller using contact details you have independently checked.',
        ],
      },
      {
        heading: 'Keep a decision record',
        paragraphs: [
          'Save the specification you sent, each dated quote, clarifications and the reason you selected a supplier. This makes later purchase orders easier to reconcile and helps prevent an informal change from being mistaken for the original offer.',
          'If a seller changes a key term, compare the revised quote against the same checklist instead of relying on the previous total.',
        ],
      },
    ],
  },
  {
    slug: 'catalogue-checklist',
    title: 'A practical catalogue checklist for small businesses',
    description: 'Build a useful online product catalogue with clear names, specifications, quantities, images and business terms.',
    audience: 'For sellers',
    readTime: '7 min read',
    sections: [
      {
        heading: 'Make each listing easy to identify',
        paragraphs: [
          'Use the name a buyer would search for, followed by the detail that distinguishes this version. Add a model or SKU when you use one internally. Avoid placing several different products in a single listing just to save time.',
          'Choose one primary category and keep names consistent across variants and catalogues. Consistency helps returning buyers compare like with like and helps your own team keep stock records aligned.',
        ],
        bullets: [
          'Use plain product names before promotional wording.',
          'Include material, grade, size or intended use when relevant.',
          'Give colour, pack size and configuration their own variant values.',
        ],
      },
      {
        heading: 'Write specifications buyers can quote against',
        paragraphs: [
          'A useful description answers the questions that normally delay a quotation: what the item is made of, how it is measured, what is included, what options exist and which use cases it suits.',
          'For wholesale products, state the minimum order quantity and any price-break quantities. Explain whether the listed amount is indicative, retail, wholesale, tax-inclusive or subject to a written quote.',
        ],
      },
      {
        heading: 'Set honest availability and delivery expectations',
        paragraphs: [
          'Keep stock status current. If a product is made to order, say so and provide a realistic dispatch range rather than presenting it as immediately available. Explain where you deliver and whether freight is included.',
          'Buyers make better decisions when they can distinguish a confirmed stock quantity from a general availability note. Update the listing when a production run, seasonal item or variant is no longer offered.',
        ],
        bullets: [
          'State dispatch time separately from courier transit time.',
          'Describe packaging, case quantity and fragile handling where relevant.',
          'Clarify samples, warranty and return conditions before an order is agreed.',
        ],
      },
      {
        heading: 'Use images you have the right to publish',
        paragraphs: [
          'Use clear, well-lit photographs of the actual product or a representative item you are entitled to show. Include more than one view when shape, finish or components matter. Avoid watermarks that obscure the item and avoid images copied from another seller.',
          'Compress large images before upload while keeping labels and important detail legible on a phone. Add useful alternative text where the publishing interface supports it.',
        ],
      },
      {
        heading: 'Keep business details in step with the catalogue',
        paragraphs: [
          'A strong catalogue is supported by a complete public business profile: correct contact channels, operating location, business type, verification status and response expectations. Review both the product and profile whenever your business terms change.',
          'MinuteWay helps buyers discover products and send structured enquiries. The seller remains responsible for confirming stock, the final quotation, payment, delivery and after-sales terms.',
        ],
      },
    ],
  },
  {
    slug: 'creator-campaign-brief',
    title: 'How to write a useful creator campaign brief',
    description: 'Give creators a clear objective, audience, deliverables, review process, usage rights and commercial terms.',
    audience: 'For brands and creators',
    readTime: '7 min read',
    sections: [
      {
        heading: 'Define the outcome, not just the format',
        paragraphs: [
          'Begin with the business outcome you want the content to support: explain a product, introduce a local business, demonstrate a use case or invite a specific audience to learn more. A format such as a Reel or a short video is a deliverable, not the campaign objective.',
          'Describe the intended audience in practical terms: location, interests, language, customer type and what they should understand after viewing. Avoid asking creators to promise sales or reach they cannot control.',
        ],
      },
      {
        heading: 'Describe the product and the boundaries',
        paragraphs: [
          'Share accurate product details, approved claims, current availability, price context and any limitations. Identify claims a creator must not make, such as unsupported health, safety, performance or environmental statements.',
          'For a Seller-linked Brand, select the existing MinuteWay business, store or product record instead of creating a second copy. If the Brand is external and has no Seller store, describe what evidence or external destination the collaboration may use.',
        ],
        bullets: [
          'Provide the correct product name, specifications and current offer terms.',
          'Supply brand assets only when you have permission to share them.',
          'Explain required disclosures for paid or gifted partnerships.',
        ],
      },
      {
        heading: 'Make deliverables and review steps explicit',
        paragraphs: [
          'List each item to be delivered, the platform, approximate length, due date, caption or link requirements and whether drafts need review before publication. State how many review rounds are included and who is responsible for sending consolidated feedback.',
          'When asking for a revision, describe the specific change needed and the reason. Keep the original submission and feedback record so both parties can see which version was reviewed.',
        ],
      },
      {
        heading: 'Agree on rights, timing and compensation',
        paragraphs: [
          'Distinguish permission to repost from permission to edit, run as a paid advertisement, use in a store or keep using after a campaign ends. Specify duration, channels, territories and whether creator attribution is required.',
          'Record the fee, payment timing, expenses, cancellation terms and what happens if a deliverable is late or cannot be published. MinuteWay records collaboration terms but does not collect advertising spend or pay creators in this implementation.',
        ],
      },
      {
        heading: 'Measure only what you can substantiate',
        paragraphs: [
          'Decide in advance which results are verifiable: a tracked MinuteWay link, an enquiry source, a platform metric supplied by an authorized integration or a creator-reported figure. Label the source and date. Do not mix self-reported audience figures with verified platform analytics.',
          'Use a short post-campaign review to record what was delivered, what was approved, what the parties learned and which numbers remain unavailable. A missing metric is more useful when it is marked unavailable than when it is guessed.',
        ],
      },
    ],
  },
]

export function findGuide(slug: string | undefined): Guide | undefined {
  return guides.find((guide) => guide.slug === slug)
}
