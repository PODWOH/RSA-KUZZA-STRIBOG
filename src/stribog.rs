
use crate::baza::{PI, TAU, A, C};
use std::fs;
use std::io;
use hex;

type Block512 = [u8; 64];

fn add_mod_512(a: &Block512, b: &Block512) -> Block512 {
    let mut result = [0u8; 64]; 
    let mut carry = 0u16;
    
    for i in (0..64).rev() {
        let sum = a[i] as u16 + b[i] as u16 + carry;
        result[i] = (sum & 0xFF) as u8;
        carry = sum >> 8;
    }
    
    result
}

fn xor_512(a: &Block512, b: &Block512) -> Block512 {
    let mut result = [0u8; 64];
    for i in 0..64 {
        result[i] = a[i] ^ b[i];
    }
    result
}

// преобразование S нелинеййная подстановка PI к каждым 8бит
fn s_transform(state: &Block512) -> Block512 {
    let mut result = [0u8; 64];
    for i in 0..64 {
        result[i] = PI[state[i] as usize];
    }
    result
}

// преобразование P перестановка блоков по 8бит согласно таблице TAU
fn p_transform(state: &Block512) -> Block512 {
    let mut result = [0u8; 64];
    for i in 0..64 {
        result[TAU[i]] = state[i];
    }
    result
}

// преобразование L проводим линейное преобразование с использованием блока А обрабатывая 64 битовые блоки за раз 
fn l_transform(state: &Block512) -> Block512 {
    let mut result = [0u8; 64];
    
    for i in 0..8 {
        let mut chunk = 0u64;
        
        for j in 0..8 {
            chunk = (chunk << 8) | state[i * 8 + j] as u64;
        }
        
        let mut transformed = 0u64;
        for j in 0..64 {
            if (chunk >> (63 - j)) & 1 == 1 {
                transformed ^= A[j];
            }
        }
        
        for j in 0..8 {
            result[i * 8 + j] = ((transformed >> (56 - j * 8)) & 0xFF) as u8;
        }
    }
    
    result
}


fn lps_transform(state: &Block512) -> Block512 {
    let s_result = s_transform(state);
    let p_result = p_transform(&s_result);
    l_transform(&p_result)
}

// Функция сжатия E 
fn e_transform(k: &Block512, m: &Block512) -> Block512 {
    let mut state = *m;
    let mut k_temp = *k;
    
    state = xor_512(&k_temp, &state);

    for i in 0..12 {
        state = lps_transform(&state);
        k_temp = lps_transform(&xor_512(&k_temp, &C[i]));
        state = xor_512(&k_temp, &state);
    }
    
    state
}

// Функция сжатия g
fn g_transform(h: &Block512, n: &Block512, m: &Block512) -> Block512 {
    let k = lps_transform(&xor_512(h, n));
    let e_result = e_transform(&k, m);
    let temp = xor_512(&e_result, h);
    xor_512(&temp, m)
}

// преобразование в вектор байт
fn int_to_vec_512(value: u64) -> Block512 {
    let mut result = [0u8; 64];
    let bytes = value.to_be_bytes();
    result[56..64].copy_from_slice(&bytes);
    result
}

//streebog core 
pub fn streebog_512(message: &[u8]) -> Block512 {
    let mut h: Block512 = [0u8; 64]; 
    let mut n: Block512 = [0u8; 64]; 
    let mut sigma: Block512 = [0u8; 64]; 
    
    let msg_len = message.len();
    let total_bits = (msg_len * 8) as u64;
    
    let mut pos = 0;
    
    while msg_len - pos >= 64 {
        let block: Block512 = message[pos..pos+64].try_into().unwrap();
        
        h = g_transform(&h, &n, &block);
        n = add_mod_512(&n, &int_to_vec_512(512));
        sigma = add_mod_512(&sigma, &block);
        
        pos += 64;
    }
    
    let remaining = msg_len - pos;
    let mut last_block: Block512 = [0u8; 64];
    
    if remaining > 0 {
        last_block[..remaining].copy_from_slice(&message[pos..]);
    }
    
    // paddibg
    if remaining < 64 {
        last_block[remaining] = 0x01;
    }
    
    h = g_transform(&h, &n, &last_block);
    
    let last_block_bits = (remaining * 8) as u64;
    n = add_mod_512(&n, &int_to_vec_512(last_block_bits));
    sigma = add_mod_512(&sigma, &last_block);
    
    let zero: Block512 = [0u8; 64];
    
    h = g_transform(&h, &zero, &n);
    h = g_transform(&h, &zero, &sigma);
    
    h
}

pub fn read_message_from_file(file_path: &str) -> io::Result<Vec<u8>> {
    fs::read(file_path)
}

pub fn save_hash_to_bin_file(hash: &[u8; 64], output_path: &str) -> io::Result<()> {
    fs::write(output_path, hash)
}

pub fn hash_file(file_path: &str) -> io::Result<[u8; 64]> {
    let hex_content = std::fs::read_to_string(file_path)?;
    let message = hex_to_bytes(&hex_content.trim()); // добавляем trim() для удаления лишних пробелов
    Ok(streebog_512(&message))
}

pub fn hash_to_hex(hash: &[u8; 64]) -> String {
    hash.iter()
        .map(|byte| format!("{:02x}", byte))
        .collect::<Vec<String>>()
        .join("")
}

pub fn print_hash(hash: &[u8; 64]) {
    let hex_string = hash_to_hex(hash);
    println!("Streebog-512 hash: {}", hex_string);
}

pub fn hex_to_bytes(hex: &str) -> Vec<u8> {
    (0..hex.len())
    .step_by(2)
    .map(|i| u8::from_str_radix(&hex[i..i + 2], 16).unwrap())
    .collect()
}