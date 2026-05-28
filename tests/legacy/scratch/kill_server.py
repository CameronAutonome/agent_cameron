import os
import subprocess

def kill_port_8000():
    try:
        # Find the PID using netstat
        output = subprocess.check_output('netstat -ano | findstr :8000', shell=True).decode()
        for line in output.splitlines():
            pid = line.strip().split()[-1]
            if pid:
                print(f'Killing process {pid} on port 8000...')
                os.system(f'taskkill /F /PID {pid}')
                return True
    except Exception as e:
        print(f'Could not kill process on port 8000: {e}')
    return False

if __name__ == '__main__':
    if kill_port_8000():
        print('Server Process Terminated successfully')
    else:
        print('Server was not running')
