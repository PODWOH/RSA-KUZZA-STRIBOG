use clap::{Arg, Command, ArgMatches};
use std::fs::File;
use std::io::{Read, Write};
use std::path::Path;
use hex;

mod kuza;
use kuza::{Kuznechik, generate_key, save_to_file, read_from_file, check_texts_match, KeySize};

fn main() -> std::io::Result<()> {
    let matches = Command::new("Kuznechik Crypto")
        .version("1.0")
        .author("hehehehehe")
        .about("hz")
        .subcommand(
            Command::new("generate-key")
                .about("Generate encryption key")
                .arg(
                    Arg::new("size")
                        .short('s')
                        .long("size")
                        .value_parser(["256", "32768"])
                        .default_value("256")
                        .help("Key size in bits")
                )
                .arg(
                    Arg::new("output")
                        .short('o')
                        .long("output")
                        .default_value("key.bin")
                        .help("Output key file")
                )
        )
        .subcommand(
            Command::new("encrypt")
                .about("Encrypt file")
                .arg(
                    Arg::new("input")
                        .short('i')
                        .long("input")
                        .default_value("input.txt")
                        .help("Input file to encrypt")
                )
                .arg(
                    Arg::new("output")
                        .short('o')
                        .long("output")
                        .default_value("encrypted.bin")
                        .help("Output encrypted file")
                )
                .arg(
                    Arg::new("key")
                        .short('k')
                        .long("key")
                        .default_value("key.bin")
                        .help("Key file")
                )
        )
        .subcommand(
            Command::new("decrypt")
                .about("Decrypt file")
                .arg(
                    Arg::new("input")
                        .short('i')
                        .long("input")
                        .default_value("encrypted.bin")
                        .help("Input file to decrypt")
                )
                .arg(
                    Arg::new("output")
                        .short('o')
                        .long("output")
                        .default_value("decrypted.txt")
                        .help("Output decrypted file")
                )
                .arg(
                    Arg::new("key")
                        .short('k')
                        .long("key")
                        .default_value("key.bin")
                        .help("Key file")
                )
        )
        .get_matches();

    match matches.subcommand() {
        Some(("generate-key", sub_matches)) => {
            generate_key_command(sub_matches)?;
        }
        Some(("encrypt", sub_matches)) => {
            encrypt_command(sub_matches)?;
        }
        Some(("decrypt", sub_matches)) => {
            decrypt_command(sub_matches)?;
        }
        _ => {
            println!("err");

        }
    }

    Ok(())
}

fn generate_key_command(matches: &ArgMatches) -> std::io::Result<()> {
    let size_str = matches.get_one::<String>("size").unwrap();
    let output_file = matches.get_one::<String>("output").unwrap();

    let key_size = match size_str.as_str() {
        "256" => KeySize::Size256,
        "32768" => KeySize::Size32768,
        _ => KeySize::Size256,
    };

    let key = generate_key(key_size);
    save_to_file(output_file, &key)?;
    
    println!("Key generated successfully!");
    println!("Key file: {}", output_file);
    println!("Key size: {} bits", size_str);
    println!("Key hex: {}", hex::encode(&key));

    Ok(())
}

fn encrypt_command(matches: &ArgMatches) -> std::io::Result<()> {
    let input_file = matches.get_one::<String>("input").unwrap();
    let output_file = matches.get_one::<String>("output").unwrap();
    let key_file = matches.get_one::<String>("key").unwrap();

    // Check if input file exists
    if !Path::new(input_file).exists() {
        eprintln!("Error: Input file '{}' not found!", input_file);
        eprintln!("Please create '{}' file with text to encrypt.", input_file);
        return Ok(());
    }

    // Read input file
    let input_data = read_from_file(input_file)?;
    println!("Read {} bytes from {}", input_data.len(), input_file);

    // Read key
    if !Path::new(key_file).exists() {
        eprintln!("Error: Key file '{}' not found!", key_file);
        eprintln!("Generate key first: cargo run -- generate-key");
        return Ok(());
    }
    let key = read_from_file(key_file)?;
    println!("Using key from: {}", key_file);

    // Encrypt
    let kuznechik = Kuznechik::new(&key);
    let encrypted_data = kuznechik.encrypt(&input_data);

    // Save encrypted data
    save_to_file(output_file, &encrypted_data)?;
    println!("Encrypted data saved to: {}", output_file);
    println!("Encrypted data size: {} bytes", encrypted_data.len());
    println!("Encrypted hex: {}", hex::encode(&encrypted_data[..encrypted_data.len()]));

    Ok(())
}

fn decrypt_command(matches: &ArgMatches) -> std::io::Result<()> {
    let input_file = matches.get_one::<String>("input").unwrap();
    let output_file = matches.get_one::<String>("output").unwrap();
    let key_file = matches.get_one::<String>("key").unwrap();

    // Check if encrypted file exists
    if !Path::new(input_file).exists() {
        eprintln!("Error: Encrypted file '{}' not found!", input_file);
        eprintln!("Please encrypt file first: cargo run -- encrypt");
        return Ok(());
    }

    // Read encrypted file
    let encrypted_data = read_from_file(input_file)?;
    println!("Read {} bytes from {}", encrypted_data.len(), input_file);

    // Read key
    if !Path::new(key_file).exists() {
        eprintln!("Error: Key file '{}' not found!", key_file);
        eprintln!("Generate key first: cargo run -- generate-key");
        return Ok(());
    }
    let key = read_from_file(key_file)?;
    println!("Using key from: {}", key_file);

    // Decrypt
    let kuznechik = Kuznechik::new(&key);
    let decrypted_data = kuznechik.decrypt(&encrypted_data);

    // Save decrypted data
    save_to_file(output_file, &decrypted_data)?;
    println!("Decrypted data saved to: {}", output_file);
    println!("Decrypted data size: {} bytes", decrypted_data.len());

    // Try to display as text if it's valid UTF-8
    match String::from_utf8(decrypted_data.clone()) {
        Ok(text) => {
            println!("Decrypted text preview (first 200 chars): {}", 
                     text.chars().take(200).collect::<String>());
        }
        Err(_) => {
            println!("Decrypted data is not valid UTF-8, displaying as hex (first 64 bytes):");
            println!("{}", hex::encode(&decrypted_data[..decrypted_data.len().min(64)]));
        }
    }

    Ok(())
}