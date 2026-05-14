import serial
import time

# Update this to your Arduino's port 
# Windows example: 'COM3'
# Mac/Linux example: '/dev/ttyACM0' or '/dev/cu.usbmodem14101'
arduino_port = 'COM3'  
baud_rate = 9600 # This MUST match the Serial.begin() in your Arduino code

try:
    # Open the connection
    ser = serial.Serial(arduino_port, baud_rate, timeout=1)
    time.sleep(2) # Give the Arduino a couple of seconds to reset after connecting
    print(f"Listening on {arduino_port}...")
    
except Exception as e:
    print(f"Oops, couldn't connect: {e}")
    exit()

# Start an infinite loop to keep reading data
while True:
    try:
        # Check if there is data waiting to be read
        if ser.in_waiting > 0:
            
            # Read the line, decode it from bytes to string, and strip off the newline characters (\n)
            raw_line = ser.readline().decode('utf-8').strip()
            
            # Split the line into a list. By default, split() separates by spaces. 
            # If your Arduino uses commas, change this to raw_line.split(',')
            data = raw_line.split() 
            
            # Make sure we actually got all 4 values before trying to use them
            if len(data) == 4:
                
                # Convert the text into actual numbers we can do math with
                tds = float(data[0])
                temp_f = float(data[1])
                humidity = float(data[2])
                light = int(data[3])
                
                # Print exactly what we received
                print(f"TDS: {tds} | Temp: {temp_f}°F | Humidity: {humidity}% | Light: {'On' if light == 1 else 'Off'}")
                
                # --- YOUR ANALYSIS STARTS HERE ---
                
                if temp_f > 85.0:
                    print("⚠️ Alert: Temperature is too high!")
                    
                if humidity < 40.0:
                    print("💧 Alert: It's a bit dry, might need water.")
                    
                if light == 0:
                    print("🌙 Dark mode activated.")
                    
            else:
                print(f"Skipped a messy line: {raw_line}")
                
    except KeyboardInterrupt:
        print("\nStopping the script...")
        break
    except Exception as e:
        print(f"Ran into an error: {e}")

# Always close the port when you're done!
ser.close()
