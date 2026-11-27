import type { Metadata } from "next";
import slides from "@/data/deck.json";

export const metadata: Metadata = { title: "The deck" };

const PPTX = "/downloads/Where_the_13.6M_comes_from.pptx";
const PDF = "/downloads/Where_the_13.6M_comes_from.pdf";

export default function Deck() {
  return (
    <div className="wrap">
      <section className="method-hero">
        <h1>The deck</h1>
        <p className="lede">
          The case as a {slides.length}-slide executive presentation: the answer first, then the evidence, the people side and next
          steps. Each slide shows the speaker notes below it.
        </p>
        <p><a href={PPTX}>Download PowerPoint</a> · <a href={PDF}>Download PDF</a></p>
      </section>
      <ol className="slides">
        {slides.map((s) => (
          <li key={s.n} id={`slide-${s.n}`}>
            <figure>
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src={`/deck/slide-${String(s.n).padStart(2, "0")}.jpg`} alt={s.alt} loading={s.n > 2 ? "lazy" : undefined}
                width={1600} height={900} />
              {s.notes && <figcaption><span className="slide-n">{s.n}</span>{s.notes}</figcaption>}
            </figure>
          </li>
        ))}
      </ol>
    </div>
  );
}
