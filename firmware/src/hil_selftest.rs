//! Factory 30-second Hardware-in-the-Loop (HIL) self-test sequence (Spec Phase 2.2).
//!
//! Uses `pins_generated` as the single source of truth for ESP32-C6 GPIOs and 7-bit I2C addresses.
//! Designed for execution over USB-C Serial/JTAG with `probe-rs` + `defmt` (see `scripts/hil_runner.sh`).

#![allow(dead_code)]

use crate::pins_generated::{
    I2C_ADDR_VEML6030, PIR_OUT_GPIO, PIR_OUT_PULL, RADAR_5V_EN_GPIO, SENS_3V3_EN_GPIO,
    UART1_RX_GPIO, UART1_TX_GPIO,
};

/// Optional external SCD40/SCD41 CO2 breakout attached to header J2.
pub const I2C_ADDR_SCD40_OPT: u8 = 0x62;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct HilStepResult {
    pub step: &'static str,
    pub passed: bool,
    pub code: i32,
}

#[derive(Debug, Clone, Copy)]
pub struct HilReport {
    pub i2c_veml6030: HilStepResult,
    pub i2c_scd40_opt: HilStepResult,
    pub ld2410_uart: HilStepResult,
    pub pir_idle_pulldown: HilStepResult,
    pub power_rails_q1_q2: HilStepResult,
    pub wifi_rssi_scan: HilStepResult,
}

impl HilReport {
    /// Required production tests must pass; optional external SCD40 is informational.
    pub fn all_required_passed(&self) -> bool {
        self.i2c_veml6030.passed
            && self.ld2410_uart.passed
            && self.pir_idle_pulldown.passed
            && self.power_rails_q1_q2.passed
            && self.wifi_rssi_scan.passed
    }
}

/// Hardware abstraction hooks implemented by the board bring-up binary.
pub trait HilProbe {
    fn i2c_ping(&mut self, addr_7bit: u8) -> bool;
    fn ld2410_read_fw_version(&mut self, tx_gpio: u8, rx_gpio: u8) -> Option<u32>;
    fn read_pir_idle_high(&mut self, gpio: u8, enforce_pulldown: bool) -> bool;
    fn toggle_power_rails(&mut self, sens_en_gpio: u8, radar_en_gpio: u8) -> bool;
    fn wifi_scan_best_rssi_dbm(&mut self) -> Option<i32>;
}

/// Execute the 5-step factory self-test sequence (< 30 s budget).
pub fn run_factory_selftest<P: HilProbe>(probe: &mut P) -> HilReport {
    let veml_ok = probe.i2c_ping(I2C_ADDR_VEML6030);
    let scd40_ok = probe.i2c_ping(I2C_ADDR_SCD40_OPT);
    let radar_fw = probe.ld2410_read_fw_version(UART1_TX_GPIO, UART1_RX_GPIO);
    let pir_high = probe.read_pir_idle_high(PIR_OUT_GPIO, PIR_OUT_PULL == crate::pins_generated::PinPull::Down);
    let rails_ok = probe.toggle_power_rails(SENS_3V3_EN_GPIO, RADAR_5V_EN_GPIO);
    let rssi = probe.wifi_scan_best_rssi_dbm();

    HilReport {
        i2c_veml6030: HilStepResult {
            step: "i2c_veml6030_0x10",
            passed: veml_ok,
            code: i32::from(veml_ok),
        },
        i2c_scd40_opt: HilStepResult {
            step: "i2c_scd40_opt_0x62",
            passed: scd40_ok,
            code: i32::from(scd40_ok),
        },
        ld2410_uart: HilStepResult {
            step: "uart_ld2410c_fw",
            passed: radar_fw.is_some(),
            code: radar_fw.unwrap_or(0) as i32,
        },
        pir_idle_pulldown: HilStepResult {
            step: "pir_gpio2_pulldown_idle",
            passed: !pir_high,
            code: i32::from(!pir_high),
        },
        power_rails_q1_q2: HilStepResult {
            step: "switched_rails_q1_q2",
            passed: rails_ok,
            code: i32::from(rails_ok),
        },
        wifi_rssi_scan: HilStepResult {
            step: "wifi_rf_rssi_continuity",
            passed: rssi.map(|dbm| dbm > -88).unwrap_or(false),
            code: rssi.unwrap_or(-127),
        },
    }
}
