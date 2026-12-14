import Link from "next/link";
import RouteArt from "../components/RouteArt";
import PublicStock from "../components/PublicStock";

const steps = [
  { title: "Request", text: "A health post asks for medicine and marks it Emergency or Normal." },
  { title: "Plan the route", text: "The district officer approves requests. The system plans one route, emergencies first." },
  { title: "Confirm receipt", text: "The health post confirms the delivery and the stock transfer is complete." },
];

export default function HomePage() {
  return (
    <div className="space-y-14">
      <section className="grid items-center gap-8 md:grid-cols-2">
        <div>
          <h1 className="text-4xl font-extrabold leading-tight md:text-5xl">
            Vaccines and medicines, on the shortest road to every health post.
          </h1>
          <p className="mt-4 max-w-md text-lg text-ink/80">
            Health posts send requests. The district hospital approves them and the
            system plans one delivery route, with emergencies first.
          </p>
          <div className="mt-6 flex flex-wrap gap-3">
            <Link href="/register" className="btn-primary">Register your health post</Link>
            <Link href="/login" className="btn-ghost">Log in</Link>
          </div>
        </div>
        <RouteArt className="w-full" />
      </section>

      <section>
        <h2 className="text-2xl font-extrabold">How a delivery works</h2>
        <ol className="mt-4 grid gap-6 md:grid-cols-3">
          {steps.map((s, i) => (
            <li key={s.title} className="border-t-4 border-hill pt-3">
              <p className="font-bold">
                <span className="mr-2 text-hill">{i + 1}</span>
                {s.title}
              </p>
              <p className="mt-1 text-ink/80">{s.text}</p>
            </li>
          ))}
        </ol>
      </section>

      <section className="rounded-xl border border-line bg-white p-6">
        <h2 className="text-2xl font-extrabold">Stock at the district hospital</h2>
        <p className="mb-4 mt-1 text-ink/70">
          Only stock with at least 6 months of shelf life is counted as available for rural health posts.
        </p>
        <PublicStock />
      </section>
    </div>
  );
}