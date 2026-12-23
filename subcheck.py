import dns.resolver
from pathlib import Path

# Resolves subdomains via DNS A records
def resolve_subdomain(sub, domain):
    name = f"{sub}.{domain}"
    try:
        answers = dns.resolver.resolve(name, "A")
        ips = [rdata.to_text() for rdata in answers]
        print(f"Resolved {name} → {', '.join(ips)}")
        return True
    # Error handling for NXDOMAIN and NoAnswer
    except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer):
        return False
    except dns.resolver.DNSException as exc:
        print(f"DNS error for {name}: {exc}")
        return False

def main():
    domain = "google.com"
    wordlist = Path("wordlist.txt")
    for line in wordlist.read_text().splitlines():
        sub = line.strip()
        if sub and not sub.startswith("#"):
            resolve_subdomain(sub, domain)

if __name__ == "__main__":
    main()