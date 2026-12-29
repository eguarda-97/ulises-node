from device import Device
import machine
import sys

def main():
    try:
        dev = Device()
        dev.main_execution()
    
    except Exception as error:
        print(sys.print_exception(error))
        machine.reset()
    
    
if __name__ == "__main__":
    main()
    