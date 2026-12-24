#!/usr/bin/env python3
"""Subdomain enumeration via DNS A record lookups."""

import argparse
import dns.exception
import dns.resolver
import queue
import threading
from pathlib import Path


def resolve_subdomain(sub, domain):
    """Check if a subdomain resolves to an A record."""
    name = f"{sub}.{domain}"
    try:
        answers = dns.resolver.resolve(name, "A")
        ips = [rdata.to_text() for rdata in answers]
        print(f"Resolved {name} → {', '.join(ips)}")
        return True
    except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer):
        return False
    except dns.exception.DNSException as exc:
        print(f"DNS error for {name}: {exc}")
    return False

def worker(subdomain_queue, domain):
    """Pull subdomains from the queue and resolve them."""
    while True:
        try:
            sub = subdomain_queue.get_nowait()
        except queue.Empty:
            return

        try:
            resolve_subdomain(sub, domain)
        finally:
            subdomain_queue.task_done()

def main():
    parser = argparse.ArgumentParser(
        prog='subcheck',
        description='Subdomain enumeration via DNS A record lookups.'
    )
    parser.add_argument('-d', '--domain', required=True, help='Target domain')
    parser.add_argument('-w', '--wordlist', required=True, help='Path to wordlist file')
    parser.add_argument('-t', '--threads', type=int, default=10, help='Number of threads')
    args = parser.parse_args()

    if args.threads < 1:
        parser.error("--threads must be at least 1")

    domain = args.domain
    wordlist = Path(args.wordlist)
    # Build queue
    subdomain_queue = queue.Queue()
    for line in wordlist.read_text().splitlines():
        sub = line.strip()
        if sub and not sub.startswith("#"):
            subdomain_queue.put(sub)
    # create worker threads to process the queue
    threads = []
    for _ in range(args.threads):
        t = threading.Thread(target=worker, args=(subdomain_queue, domain))
        threads.append(t)
        t.start()

    for t in threads: t.join()


if __name__ == "__main__":
    main()