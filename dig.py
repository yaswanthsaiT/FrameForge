import subprocess

print("=" * 40)
print("DIG v0.1")
print("=" * 40)

print("\nCPU:")
cpu = subprocess.getoutput("lscpu | grep 'Model name'")
print(cpu)

print("\nRAM:")
ram = subprocess.getoutput("free -h | grep Mem")
print(ram)

print("\nGPU:")
gpu = subprocess.getoutput("lspci | grep -i 'vga'")
print(gpu)

print("\nPerformance Analysis")

if "Intel" in gpu:
    print("Detected Intel Integrated Graphics")
    print("Recommendation:")
    print("- 720p gaming")
    print("- Low shadows")
    print("- Close background applications")
else:
    print("Unknown GPU")
