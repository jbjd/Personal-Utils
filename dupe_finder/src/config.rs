use std::env::Args;

pub struct Flags;
impl Flags {
    pub const RECURSE: &str = "-r";
}

pub struct Config {
    pub recurse: bool,
}
impl Config {
    pub fn new(args: Args) -> Self {
        let mut recurse: bool = false;

        for arg in args {
            if arg == Flags::RECURSE.to_string() {
                recurse = true;
                break; // Since only one config
            }
        }

        Self { recurse: recurse }
    }
}
