/-! Recovered arithmetic words mean the hidden ones for every natural number, not only below 15.
    Lean core only.  Check with:  lean Recovered.lean -/
def Even' (n : Nat) := n % 2 = 0
def Prime' (p : Nat) := 1 < p ∧ ∀ d, d ∣ p → d = 1 ∨ d = p

/-- even, recovered as "some y with y + y = n" -/
theorem even_recovered (n : Nat) : (∃ y, y + y = n) ↔ Even' n :=
  ⟨fun ⟨y, h⟩ => by unfold Even'; omega, fun h => ⟨n / 2, by unfold Even' at h; omega⟩⟩

/-- at most, recovered as "some z with x + z = y" -/
theorem leq_recovered (x y : Nat) : (∃ z, x + z = y) ↔ x ≤ y :=
  ⟨fun ⟨z, h⟩ => by omega, fun h => ⟨y - x, by omega⟩⟩

/-- successor, recovered in two ways -/
theorem succ_recovered (x y : Nat) : (∃ z, x + z = y ∧ z = 1) ↔ y = x + 1 :=
  ⟨fun ⟨z, h, k⟩ => by omega, fun h => ⟨1, by omega, rfl⟩⟩
theorem succ_recovered' (x y : Nat) : (∀ z, z = 1 → x + z = y) ↔ y = x + 1 :=
  ⟨fun h => (h 1 rfl).symm, fun h z hz => by omega⟩

/-- proper divisor, recovered through its complement -/
theorem properdiv_recovered (x y : Nat) : ¬(x ∣ y → x = y) ↔ (x ∣ y ∧ x ≠ y) := by
  constructor
  · intro h; exact ⟨Classical.byContradiction fun k => h fun a => absurd a k, fun e => h fun _ => e⟩
  · intro ⟨a, b⟩ h; exact b (h a)
theorem properdiv_recovered' (x y : Nat) : ¬(x ∣ y → y ∣ x) ↔ (x ∣ y ∧ x ≠ y) := by
  constructor
  · intro h; exact ⟨Classical.byContradiction fun k => h fun a => absurd a k, fun e => h fun a => e ▸ a⟩
  · intro ⟨a, b⟩ h; exact b (Nat.dvd_antisymm a (h a))

/-- the number two, recovered as "even and prime" -/
theorem two_recovered (n : Nat) : (Even' n ∧ Prime' n) ↔ n = 2 := by
  constructor
  · intro ⟨h, _, p⟩; rcases p 2 (Nat.dvd_of_mod_eq_zero h) with h | h <;> omega
  · intro h; subst h
    refine ⟨rfl, by omega, fun d hd => ?_⟩
    have := Nat.le_of_dvd (by omega) hd
    rcases d with _ | _ | _ | d
    · have := Nat.eq_zero_of_zero_dvd hd; omega
    · exact .inl rfl
    · exact .inr rfl
    · omega

/-- the disguise that started this study: n-1 and n+1 are coprime exactly when n is even -/
theorem even_disguised (n : Nat) (h : 0 < n) : Nat.gcd (n - 1) (n + 1) = 1 ↔ Even' n := by
  have e : Nat.gcd (n - 1) (n + 1) ∣ 2 := by
    have a := Nat.dvd_sub (Nat.gcd_dvd_right (n - 1) (n + 1)) (Nat.gcd_dvd_left (n - 1) (n + 1))
    have : n + 1 - (n - 1) = 2 := by omega
    rwa [this] at a
  have a := Nat.gcd_dvd_left (n - 1) (n + 1); have b := Nat.gcd_dvd_right (n - 1) (n + 1)
  have l := Nat.le_of_dvd (by omega) e
  unfold Even'
  constructor
  · intro g; apply Classical.byContradiction; intro k
    have : 2 ∣ Nat.gcd (n - 1) (n + 1) := Nat.dvd_gcd (by omega) (by omega)
    rw [g] at this; omega
  · intro k
    generalize Nat.gcd (n - 1) (n + 1) = g at *
    rcases g with _ | _ | _ | g
    · omega
    · rfl
    · omega
    · omega

/-- "every point is a value" was recovered for "injective". On finite sets they agree; in general neither implies the other. -/
theorem injective_is_not_surjective :
    (∃ f : Nat → Nat, (∀ x y, f x = f y → x = y) ∧ ¬ ∀ y, ∃ x, f x = y) ∧
    (∃ f : Nat → Nat, (∀ y, ∃ x, f x = y) ∧ ¬ ∀ x y, f x = f y → x = y) := by
  refine ⟨⟨Nat.succ, fun x y h => Nat.succ.inj h, fun h => ?_⟩, ⟨Nat.pred, fun y => ⟨y + 1, rfl⟩, fun h => ?_⟩⟩
  · obtain ⟨x, h⟩ := h 0; exact Nat.succ_ne_zero x h
  · have := h 0 1 rfl; omega

#print axioms two_recovered
#print axioms even_disguised
