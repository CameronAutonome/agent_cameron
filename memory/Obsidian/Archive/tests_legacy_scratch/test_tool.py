import subprocess

def test():
    # This uses 'ls' which is approved in our seed file
    result = subprocess.run("ls", shell=True, capture_output=True, text=True)
    print(f"Output: {result.stdout}")

if __name__ == "__main__":
    test()
