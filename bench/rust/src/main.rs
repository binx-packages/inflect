// The same work as ../../../inflect_bench.bx, with the Rust crates:
// cargo run --release. The middle of 10 batches of about 25 ms, as binx bench.
use convert_case::{Case, Casing};
use heck::{ToSnakeCase, ToUpperCamelCase};
use std::hint::black_box;
use std::time::Instant;

const ONES: [&str; 16] = [
    "category", "order", "person", "box", "status", "invoice", "address", "child", "delivery", "wolf", "matrix",
    "company", "bus", "quiz", "house", "shipment",
];
const MANYS: [&str; 16] = [
    "categories", "orders", "people", "boxes", "statuses", "invoices", "addresses", "children", "deliveries",
    "wolves", "matrices", "companies", "buses", "quizzes", "houses", "shipments",
];
const NAMES: [&str; 8] = [
    "OrderLine", "XMLHttpRequest", "customerAddress", "shipping_rate_id", "InvoicePayment", "Product",
    "userAccountSettings", "delivery-window",
];
const TEXTS: [&str; 4] = [
    "Café de Montréal", "Les 10 meilleurs bagels du Mile End (2026)", "L'été à Québec: où manger?",
    "Opening hours & directions",
];

fn each(name: &str, list: &[&str], f: impl Fn(&str) -> String) {
    let pass = || {
        for s in list {
            black_box(f(black_box(s)));
        }
    };
    let t = Instant::now();
    let mut calls = 0u32;
    while t.elapsed().as_millis() < 25 {
        pass();
        calls += 1;
    }
    let mut times: Vec<f64> = (0..10)
        .map(|_| {
            let t = Instant::now();
            for _ in 0..calls {
                pass();
            }
            t.elapsed().as_nanos() as f64 / calls as f64
        })
        .collect();
    times.sort_by(|a, b| a.total_cmp(b));
    println!("{name:<28} {:>9.0} ns", times[5]);
}

fn main() {
    each("plural Inflector", &ONES, |s| inflector::string::pluralize::to_plural(s));
    each("singular Inflector", &MANYS, |s| inflector::string::singularize::to_singular(s));
    each("snake heck", &NAMES, |s| s.to_snake_case());
    each("snake convert_case", &NAMES, |s| s.to_case(Case::Snake));
    each("snake Inflector", &NAMES, |s| inflector::cases::snakecase::to_snake_case(s));
    each("pascal heck", &NAMES, |s| s.to_upper_camel_case());
    each("pascal convert_case", &NAMES, |s| s.to_case(Case::Pascal));
    each("pascal Inflector", &NAMES, |s| inflector::cases::pascalcase::to_pascal_case(s));
    each("table Inflector", &NAMES, |s| inflector::cases::tablecase::to_table_case(s));
    each("slug slug", &TEXTS, |s| slug::slugify(s));
    each("ascii deunicode", &TEXTS, |s| deunicode::deunicode(s));
}
