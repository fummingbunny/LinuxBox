fn main() {
    println!("Hello from LinuxBox");
}

#[test]
fn greeting_is_nonempty() {
    assert!(!"Hello from LinuxBox".is_empty());
}
