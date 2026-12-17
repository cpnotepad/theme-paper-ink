// SPDX-License-Identifier: MIT
//! A tiny reading-list fixture for the Paper & Ink theme.

struct Book {
    title: &'static str,
    minutes: u16,
}

fn main() {
    let shelf = [
        Book { title: "纸上星光", minutes: 42 },
        Book { title: "A Field Guide to Dusk", minutes: 28 },
    ];
    // A quiet shelf, not a race.
    for book in shelf {
        println!("{} · {} minutes", book.title, book.minutes);
    }
}
