// The same work as ../../inflect_bench.bx, with the Go packages:
// go test -bench .
package inflectbench

import (
	"testing"

	pluralize "github.com/gertd/go-pluralize"
	"github.com/gosimple/slug"
	"github.com/gosimple/unidecode"
	"github.com/iancoleman/strcase"
	"github.com/jinzhu/inflection"
)

var ones = []string{"category", "order", "person", "box", "status", "invoice", "address", "child",
	"delivery", "wolf", "matrix", "company", "bus", "quiz", "house", "shipment"}
var manys = []string{"categories", "orders", "people", "boxes", "statuses", "invoices", "addresses", "children",
	"deliveries", "wolves", "matrices", "companies", "buses", "quizzes", "houses", "shipments"}
var names = []string{"OrderLine", "XMLHttpRequest", "customerAddress", "shipping_rate_id",
	"InvoicePayment", "Product", "userAccountSettings", "delivery-window"}
var texts = []string{"Café de Montréal", "Les 10 meilleurs bagels du Mile End (2026)",
	"L'été à Québec: où manger?", "Opening hours & directions"}

var client = pluralize.NewClient()
var sink int

func each(b *testing.B, list []string, f func(string) string) {
	b.ReportAllocs()
	for b.Loop() {
		for _, s := range list {
			sink += len(f(s))
		}
	}
}

func BenchmarkPluralInflection(b *testing.B)   { each(b, ones, inflection.Plural) }
func BenchmarkPluralPluralize(b *testing.B)    { each(b, ones, client.Plural) }
func BenchmarkSingularInflection(b *testing.B) { each(b, manys, inflection.Singular) }
func BenchmarkSingularPluralize(b *testing.B)  { each(b, manys, client.Singular) }
func BenchmarkSnakeStrcase(b *testing.B)       { each(b, names, strcase.ToSnake) }
func BenchmarkPascalStrcase(b *testing.B)      { each(b, names, strcase.ToCamel) }
func BenchmarkTable(b *testing.B) {
	each(b, names, func(s string) string { return inflection.Plural(strcase.ToSnake(s)) })
}
func BenchmarkSlug(b *testing.B)  { each(b, texts, slug.Make) }
func BenchmarkASCII(b *testing.B) { each(b, texts, unidecode.Unidecode) }
