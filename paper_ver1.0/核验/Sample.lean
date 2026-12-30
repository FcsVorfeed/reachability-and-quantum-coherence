import Std
set_option autoImplicit false
open Lean.Grind
namespace Observable.Sample
variable {R : Type} [CommRing R] [LE R] [LT R] [Std.LawfulOrderLT R]
    [Std.IsLinearOrder R] [OrderedRing R]

/-- q is the diagonal outcome probability, u the squared difference of
    square roots, z the signed ratio and c an upper bound for |a|. -/
theorem scalar (q u z a b c : R) (hq : 0 ≤ q) (hlo : -1 ≤ z) (hhi : z ≤ 1)
    (ha : -c ≤ a) (hb : a ≤ c) (hu : u = z*(a+b)) (hs : q*z^2 ≤ u) :
    q*u ≤ 2*q*c + b^2 := by
  have za : z*a ≤ c := by
    by_cases h : 0 ≤ a
    · have := OrderedRing.mul_le_mul_of_nonneg_right hhi h
      grind
    · have ha' : 0 ≤ -a := by grind
      have := OrderedRing.mul_le_mul_of_nonneg_right hlo ha'
      grind
  have := OrderedRing.mul_le_mul_of_nonneg_left za hq
  have hsq := OrderedRing.sq_nonneg (a := q*z-b)
  have mul := OrderedRing.mul_le_mul_of_nonneg_left hs hq
  have ident : q*u = q*(z*a) + q*z*b := by rw [hu]; grind
  grind

/-- Lower test, x,y are square roots of acceptance probabilities. -/
theorem heavy (x y w : R) (hy : 0 ≤ y) (hl : 2*y ≤ x)
    (mass : w ≤ x^2) : w ≤ 4*(x-y)^2 := by
  have h : 0 ≤ x-2*y := by grind
  have h' : 0 ≤ 3*x-2*y := by grind
  have := OrderedRing.mul_nonneg h h'
  grind

variable [DecidableLE R]

/-- Cost for one noise probability in the capped first moment. -/
def cap (a x : R) : R := if a*x ≤ 1 then x*(a*x) else x

theorem fold_pair (a x y : R) (ha : 0 ≤ a) (hy : 0 ≤ y) (hx : y ≤ x) :
    cap a (x+y) ≤ 4 * cap a x := by
  have x0 : 0 ≤ x := by grind
  have s0 : 0 ≤ x+y := by grind
  have sub : 0 ≤ x-y := by grind
  have h3 : 0 ≤ 3*x+y := by grind
  have prod := OrderedRing.mul_nonneg ha (OrderedRing.mul_nonneg sub h3)
  have le : (x+y)*(a*(x+y)) ≤ 4*(x*(a*x)) := by grind
  unfold cap
  split <;> split
  · exact le
  · have h : a*(x+y) ≤ 1 := by assumption
    have := OrderedRing.mul_le_mul_of_nonneg_left h s0
    grind
  · have h : 1 ≤ a*(x+y) := by grind
    have := OrderedRing.mul_le_mul_of_nonneg_left h s0
    grind
  · grind

end Observable.Sample

#print Observable.Sample.cap
#check Observable.Sample.scalar
#check Observable.Sample.heavy
#check Observable.Sample.fold_pair
#print axioms Observable.Sample.scalar
#print axioms Observable.Sample.heavy
#print axioms Observable.Sample.fold_pair

