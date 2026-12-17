// SPDX-License-Identifier: MIT
//! Independent example transformation. The selection command changes ASCII
//! letters only and preserves Unicode bytes outside the ASCII range.
#![cfg_attr(target_arch = "wasm32", no_std)]

#[cfg(target_arch = "wasm32")]
mod sdk;

#[cfg(target_arch = "wasm32")]
#[panic_handler]
fn panic(_: &core::panic::PanicInfo<'_>) -> ! {
    core::arch::wasm32::unreachable()
}

#[cfg(any(test, target_arch = "wasm32"))]
fn upper_ascii(bytes: &mut [u8], input_len: usize) -> Option<usize> {
    bytes.get_mut(..input_len)?.make_ascii_uppercase();
    Some(input_len)
}

#[cfg(target_arch = "wasm32")]
crate::selection_plugin!(262144; sample_upper => upper_ascii);

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn only_ascii_letters_change() {
        let mut text = "port 你好 café".as_bytes().to_vec();
        let len = text.len();
        assert_eq!(upper_ascii(&mut text, len), Some(len));
        assert_eq!(text, "PORT 你好 CAFé".as_bytes());
    }
}
