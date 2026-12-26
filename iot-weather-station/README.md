# IoT weather station with an ESP8266 and a BME680

Solo course project for Microprocessors and Microcontrollers (BECE204L), VIT Vellore, 2025. **Course grade: A**

> Written up in December 2026 from my project slides. Photos and code will be added if I recover them.

## What it does

An ESP8266 Wi-Fi board reads a BME680 sensor, which measures temperature, humidity, air pressure and gas. The readings are shown on a mobile dashboard.

## Wiring

The sensor uses I2C, so it needs two data wires and power.

| BME680 pin | ESP8266 (NodeMCU) pin | Purpose |
|---|---|---|
| VCC | 3V3 | Power |
| GND | GND | Ground |
| SCL | D1 (GPIO 5) | I2C clock |
| SDA | D2 (GPIO 4) | I2C data |

## Why these parts

- The ESP8266 has Wi-Fi built in, so it needs no separate network module.
- One BME680 covers four measurements, so the circuit stays small.

## Credit

I did this project alone. This README was written with help from Claude (AI) from my slides.

## Photos

![Live dashboard](images/01-dashboard-live.png)

The mobile dashboard shows live temperature, humidity, air pressure and air-quality readings from the BME680. The other photos show the sensor wired to the ESP8266 board over I2C.
