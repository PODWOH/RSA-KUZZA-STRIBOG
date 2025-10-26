use std::io;
mod baza;
mod stribog;
use stribog::{streebog_512,print_hash, save_hash_to_bin_file, hash_file, hash_to_hex, hex_to_bytes};
use hex;
use itertools::Itertools;

fn main() -> io::Result<()>{
    // let message_entered = "fbe2e5f0eee3c820fbeafaebef20fffbf0e1e0f0f520e0ed20e8ece0ebe5f0f2f120fff0eeec20f120faf2fee5e2202ce8f6f3ede220e8e6eee1e8f0f2d1202ce8f0f2e5e220e5d1";
    // let message = hex_to_bytes(message_entered);
    // println!("Message length: {} bytes", message.len());
    
    // let hash512 = streebog_512(&message);
    // println!();
    // println!("Computed hash: {}", hash_to_hex(&hash512));

    // save_hash_to_bin_file(&hash512, "hash.bin");

    let input_file = "test_message.txt";

    match hash_file(input_file)  {
        Ok(file_hash) => {
            println!("ffile: {}", input_file);
            print_hash(&file_hash);

            save_hash_to_bin_file(&file_hash, "hash.bin")?;
            println!("saveed");

        }
        Err(e) => {
            eprintln!("Err {}", e);
        }

    }
 





    Ok(())
}