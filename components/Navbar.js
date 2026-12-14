"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { useRouter, usePathname } from "next/navigation";
import { getUser, logout } from "../lib/auth";

// Menu links for each role
const adminLinks = [
  ["Dashboard", "/admin/dashboard"],
  ["Stock", "/admin/stock"],
  ["Requests", "/admin/requests"],
];
const postLinks = [
  ["Dashboard", "/healthpost/dashboard"],
  ["My requests", "/healthpost/requests"],
];

export default function Navbar() {
  const [user, setUser] = useState(null);
  const router = useRouter();
  const pathname = usePathname();

  useEffect(() => {
    setUser(getUser());
  }, [pathname]);

  function handleLogout() {
    logout();
    setUser(null);
    router.push("/login");
  }

  const links = !user ? [] : user.role === "ADMIN" ? adminLinks : postLinks;

  return (
    <header className="border-b border-line bg-white">
      <nav className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-4 py-3">
        <Link href="/" className="flex items-center gap-2 text-xl font-extrabold text-hill">
          <svg width="28" height="28" viewBox="0 0 28 28" aria-hidden="true">
            <rect width="28" height="28" rx="7" fill="#0b4f4a" />
            <path d="M7 20 L14 10 L21 15" fill="none" stroke="#fff" strokeWidth="2.5" strokeDasharray="1 4" strokeLinecap="round" />
            <circle cx="21" cy="15" r="3" fill="#c62f2f" />
          </svg>
          RuralConnect
        </Link>

        <div className="flex flex-wrap items-center gap-4 text-sm">
          {links.map(([label, href]) => (
            <Link
              key={href}
              href={href}
              className={`font-semibold text-hill hover:underline ${
                pathname === href ? "underline underline-offset-4" : ""
              }`}
            >
              {label}
            </Link>
          ))}

          {user ? (
            <>
              <span className="hidden text-ink/70 sm:inline">{user.name}</span>
              <button onClick={handleLogout} className="btn-ghost">Log out</button>
            </>
          ) : (
            <>
              <Link href="/login" className="font-semibold text-hill hover:underline">Log in</Link>
              <Link href="/register" className="btn-primary">Register</Link>
            </>
          )}
        </div>
      </nav>
    </header>
  );
}