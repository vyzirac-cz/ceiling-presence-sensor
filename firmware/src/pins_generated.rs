// Hardware GPIO pin definitions for ceiling_presence_sensor_v4_1.
// Board: ceiling_presence_sensor_v4_1 | MCU: ESP32-C6-WROOM-1-N8
#![allow(dead_code)]

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum PinPull {
    None,
    Up,
    Down,
}

/// U3 pin 8
pub const I2C_SDA_GPIO: u8 = 0;
/// U3 pin 9
pub const I2C_SCL_GPIO: u8 = 1;
/// U3 pin 27; keep Pull::Down at boot
pub const PIR_OUT_GPIO: u8 = 2;
pub const PIR_OUT_PULL: PinPull = PinPull::Down;
/// U3 pin 26
pub const RADAR_OUT_GPIO: u8 = 3;
/// U3 pin 6
pub const UART1_TX_GPIO: u8 = 6;
/// U3 pin 7
pub const UART1_RX_GPIO: u8 = 7;
/// U3 pin 10
pub const GPIO8_STRAP_GPIO: u8 = 8;
/// U3 pin 15
pub const BOOT_GPIO: u8 = 9;
/// U3 pin 13
pub const USB_DM_GPIO: u8 = 12;
/// U3 pin 14
pub const USB_DP_GPIO: u8 = 13;
/// U3 pin 16
pub const LED_CTRL_GPIO: u8 = 18;
/// U3 pin 18
pub const SENS_3V3_EN_GPIO: u8 = 20;
/// U3 pin 19
pub const RADAR_5V_EN_GPIO: u8 = 21;

// 7-bit I2C device addresses
pub const I2C_ADDR_VEML6030: u8 = 0x10; // I2C0
