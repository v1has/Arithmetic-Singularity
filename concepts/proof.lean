/- The instrument kept using "n-1 and n+1 are coprime" where a person says "n is even". They are the same: with m = n-1. Lean 4 core only. -/
theorem parity_in_disguise (m : Nat) : Nat.Coprime m (m + 2) ↔ m % 2 = 1 := by
  have h : Nat.gcd m (m + 2) = Nat.gcd 2 m := by
    rw [Nat.gcd_comm 2 m, Nat.add_comm m 2]; simp
  unfold Nat.Coprime; rw [h, Nat.gcd_rec]
  rcases Nat.mod_two_eq_zero_or_one m with e | e <;> simp [e]
/- multiplying by a loses nothing mod m when a and m are coprime: the law transfer picked for mod/multiply -/
/- Core Lean only, no Mathlib: the "missing word" is exactly what decides whether x ↦ a·x + c forgets anything mod m. -/
theorem lossless_of_coprime {a c m x y : Nat} (h : Nat.Coprime m a) (hx : x < m) (hy : y < m)
    (e : (a * x + c) % m = (a * y + c) % m) : x = y := by
  have key : ∀ {x y : Nat}, x ≤ y → y < m → (a * x + c) % m = (a * y + c) % m → x = y := by
    intro x y hxy hy e
    have hm : a * x ≤ a * y := Nat.mul_le_mul_left a hxy
    have d : m ∣ (a * y + c) - (a * x + c) := Nat.dvd_of_mod_eq_zero (Nat.sub_mod_eq_zero_of_mod_eq e.symm)
    have s : (a * y + c) - (a * x + c) = a * (y - x) := by rw [Nat.mul_sub]; omega
    rw [s] at d
    have d3 : m ∣ y - x := h.dvd_of_dvd_mul_left d
    have := Nat.eq_zero_of_dvd_of_lt d3 (by omega)
    omega
  rcases Nat.le_total x y with l | l
  · exact key l hy e
  · exact (key l hx e.symm).symm
#print axioms lossless_of_coprime
