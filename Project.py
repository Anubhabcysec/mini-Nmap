import socket
import os
import platform

def host_alive(host):
   
    code = "-n" if platform.system().lower() == "windows" else "-c"
    
    if platform.system().lower() == "windows":
        null = " > nul 2>&1"
    else:
        null = " > /dev/null 2>&1"
    cmd = f"ping {code} 1 {host}{null}"
    return os.system(cmd) == 0

common_ports = {
    21: "FTP",
    22: "SSH",
    23: "Telnet",
    53: "DNS",
    80: "HTTP",
    443: "HTTPS",
    3306: "MySQL"
}

target = input("Enter the IP address or hostname to scan: ").strip()
if not target:
    print("No target provided. Exiting.")
    raise SystemExit

try:
    resolved_ip = socket.gethostbyname(target)
except Exception as e:
    print(f"Could not resolve '{target}': {e}")
    raise SystemExit

port_input = input("Enter start and end port separated by space (e.g. 1 1000) or a single port (e.g. 80): ").strip()
try:
    parts = port_input.split()
    if len(parts) == 1:
        start = end = int(parts[0])
    elif len(parts) == 2:
        start, end = int(parts[0]), int(parts[1])
    else:
        raise ValueError("Wrong format")
    if start < 1 or end > 65535 or start > end:
        raise ValueError("Invalid port range")
except Exception as e:
    print("Invalid port input. Use e.g. '80' or '1 1000'. Error:", e)
    raise SystemExit

print(f"\nResolved: {target} -> {resolved_ip}")
if not host_alive(resolved_ip):
    print(f"[!] Host {resolved_ip} did not respond to ping.")
    choice = input("Do you still want to attempt scanning anyway? (y/N): ").strip().lower()
    if choice != 'y':
        print("Exiting.")
        raise SystemExit


open_ports = []        
print(f"\nScanning {resolved_ip} ports {start} to {end} (this may take a while)...\n")

for port in range(start, end + 1):
    
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(0.5)
    try:
        result = s.connect_ex((resolved_ip, port))  
        if result == 0:
            open_ports.append(port)
            if port in common_ports:
                print(f"[+] Port {port} OPEN -> {common_ports[port]}")
            else:
                print(f"[+] Port {port} OPEN")
        else:
            pass
    except Exception as e:
        
        print(f"[!] Error scanning port {port}: {e}")
    finally:
        s.close()


print("\n--- Scan complete ---")
if open_ports:
    print("Open ports found:")
    for p in open_ports:
        svc = common_ports.get(p, "")
        if svc:
            print(f"  {p}  -> {svc}")
        else:
            print(f"  {p}")
else:
    print("No open ports found in the requested range.")
