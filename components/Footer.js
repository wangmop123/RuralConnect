import Link from "next/link";

export default function Footer() {
  return (
    <footer className="mt-12 border-t border-line bg-white">
      <div className="mx-auto flex max-w-6xl flex-col gap-4 px-4 py-6 text-sm md:flex-row md:items-center md:justify-between">
        <div>
          <p className="font-extrabold text-hill">RuralConnect</p>
          <p className="text-ink/70">
            Vaccine and medicine distribution using a Priority Vehicle Routing Algorithm.
          </p>
          <p className="text-ink/70">BCA final year project, Tribhuvan University.</p>
        </div>

        <div className="flex gap-4 font-semibold text-hill">
          <Link href="/" className="hover:underline">Home</Link>
          <Link href="/login" className="hover:underline">Log in</Link>
          <Link href="/register" className="hover:underline">Register</Link>
        </div>
      </div>
      <p className="border-t border-line px-4 py-3 text-center text-xs text-ink/60">
        Health posts, roads and stock shown in this system are sample data based on Sindhupalchok.
      </p>
    </footer>
  );
}