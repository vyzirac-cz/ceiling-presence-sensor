//! Loxone Miniserver Virtual UDP Input payload formatter.
//! Format: `<room_id>_p=<0|1>;<room_id>_l=<lux>` (e.g. `obyvak_p=1;obyvak_l=145`).

use core::fmt::Write;
use embassy_time::Duration;
use heapless::String;

pub const EDGE_DUPLICATE_DELAY: Duration = Duration::from_millis(40);
pub const HEARTBEAT_INTERVAL: Duration = Duration::from_secs(20);

pub fn format_loxone_datagram(room_id: &str, occupied: bool, lux: u32) -> String<96> {
    let mut out: String<96> = String::new();
    let p = u8::from(occupied);
    let _ = write!(&mut out, "{room_id}_p={p};{room_id}_l={lux}");
    out
}
