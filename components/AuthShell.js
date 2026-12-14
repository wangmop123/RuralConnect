import RouteArt from "./RouteArt";

export default function AuthShell({ title, intro, children }) {
  return (
    <div className="mx-auto grid max-w-4xl overflow-hidden rounded-xl border border-line bg-white md:grid-cols-2">
      <div className="hidden bg-frost p-8 md:flex md:flex-col md:justify-between">
        <p className="text-lg font-semibold text-hill">{intro}</p>
        <RouteArt className="w-full" />
      </div>
      <div className="p-8">
        <h1 className="mb-6 text-3xl font-extrabold">{title}</h1>
        {children}
      </div>
    </div>
  );
}